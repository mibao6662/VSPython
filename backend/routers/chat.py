# -*- coding: utf-8 -*-
"""智能问诊路由 — 会话管理 + AI 对话（SSE 流式）"""

import asyncio
import json
import logging
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from schemas import SessionCreate, SessionResponse, MessageCreate, MessageResponse
from database import get_db, SessionLocal
from models.user import User
from models.chat import ChatSession, ChatMessage
from auth import require_user
from utils.deepseek import chat_stream, extract_symptoms, build_consultation_prompt
from utils.trace import add_trace
from algorithms.syndrome import symptom_vocabulary, classify_symptoms

router = APIRouter()
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════
# 会话管理
# ═══════════════════════════════════════════════════════

@router.post("/session", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    body: SessionCreate,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """创建新的问诊会话"""
    session = ChatSession(user_id=current_user.id, title=body.title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=list[SessionResponse])
def list_sessions(
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """获取当前用户的所有问诊历史（按创建时间倒序）"""
    return (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.created_at.desc())
        .all()
    )


@router.get("/session/{session_id}/messages", response_model=list[MessageResponse])
def get_messages(
    session_id: int,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """获取指定会话的所有消息"""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此会话")
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )


# ═══════════════════════════════════════════════════════
# 发送消息 + AI 流式回复
# ═══════════════════════════════════════════════════════

@router.post("/message")
async def send_message(
    body: MessageCreate,
    current_user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """发送问诊消息，SSE 流式返回 AI 回复"""
    # 验证会话归属
    session = db.query(ChatSession).filter(ChatSession.id == body.session_id).first()
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    if session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此会话")

    # 保存用户消息（同时记一条问诊学习轨迹）
    user_msg = ChatMessage(session_id=body.session_id, sender="user", content=body.content)
    db.add(user_msg)
    add_trace(db, "consult", user_id=current_user.id)
    db.commit()
    db.refresh(user_msg)

    # 构造对话历史
    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == body.session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    messages = [
        {"role": msg.sender, "content": msg.content}
        for msg in history
    ]

    # ── 本地辨证：抽取症状 → 规则匹配 → 构造带结论的系统提示词 ──
    # 抽取失败不影响对话主流程；此处再兜一层，确保路由不会被拖垮
    # symptoms 三态：None=抽取失败（不推送 syndrome，侧栏保留上次结果），[]=成功但无症状
    symptoms: list[str] | None = None
    try:
        vocab = symptom_vocabulary()
        symptoms = await extract_symptoms(messages, vocab)
    except Exception as e:
        logger.warning(f"症状抽取环节异常，跳过本地辨证: {e}")
        symptoms = None
    results = classify_symptoms(symptoms) if symptoms else []
    local_dx = results[0] if results else None
    system_prompt = build_consultation_prompt(local_dx)

    async def event_stream() -> AsyncGenerator[str, None]:
        # Bug fix 1: 创建独立 DB 会话，不依赖外层已关闭的 session
        stream_db = SessionLocal()
        try:
            # 先推送本地辨证结果（前端侧栏据此实时更新）
            # 抽取失败时不推送，避免前端把侧栏清空；保留上一次结果
            if symptoms is not None:
                yield f"data: {json.dumps({'type': 'syndrome', 'symptoms': symptoms, 'candidates': results}, ensure_ascii=False)}\n\n"

            full_content = ""
            reasoning_parts: list[str] = []

            async for chunk in chat_stream(messages, system_prompt):
                if chunk["type"] == "content":
                    full_content += chunk["text"]
                    yield f"data: {json.dumps({'type': 'content', 'text': chunk['text']}, ensure_ascii=False)}\n\n"
                elif chunk["type"] == "reasoning":
                    reasoning_parts.append(chunk["text"])
                await asyncio.sleep(0)

            # Bug fix 2: 保存 reasoning_content（DeepSeek 思维链）
            reasoning_text = "".join(reasoning_parts) if reasoning_parts else None

            # 流结束，用独立 session 保存 AI 回复到数据库
            assistant_msg = ChatMessage(
                session_id=body.session_id,
                sender="assistant",
                content=full_content,
                reasoning_content=reasoning_text,
            )
            stream_db.add(assistant_msg)
            stream_db.commit()
            stream_db.refresh(assistant_msg)

            yield f"data: {json.dumps({'type': 'done', 'message_id': assistant_msg.id}, ensure_ascii=False)}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'text': str(e)}, ensure_ascii=False)}\n\n"
        finally:
            stream_db.close()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
