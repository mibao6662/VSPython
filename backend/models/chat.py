# -*- coding: utf-8 -*-
"""问诊会话相关表 (chat_sessions, chat_messages)"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class ChatSession(Base):
    """问诊会话表 — 管理学生的问诊历史记录"""
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="会话ID"
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False, comment="关联的学生ID"
    )
    title: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="会话标题（如'咳嗽伴畏寒问诊'）"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, server_default=func.now(), comment="创建时间"
    )

    # ── 关联 ─────────────────────────────────────────
    user: Mapped["User"] = relationship("User", back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="session", cascade="all, delete-orphan",
        order_by="ChatMessage.created_at",
    )

    def __repr__(self) -> str:
        return f"<ChatSession(id={self.id}, title='{self.title}')>"


class ChatMessage(Base):
    """问诊消息明细表 — 记录单轮对话及 DeepSeek 思维链推理过程"""
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(
        primary_key=True, autoincrement=True, comment="消息ID"
    )
    session_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("chat_sessions.id"), nullable=False, comment="关联的会话ID"
    )
    sender: Mapped[str] = mapped_column(
        String(10), nullable=False, comment="发送方 ('user' 或 'assistant')"
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, comment="对话文本（最终中医诊断或回答）"
    )
    reasoning_content: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="DeepSeek 的深度思考过程 (Thinking Process)"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, server_default=func.now(), comment="发送时间"
    )

    # ── 关联 ─────────────────────────────────────────
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")

    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, sender='{self.sender}')>"
