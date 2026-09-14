# -*- coding: utf-8 -*-
"""问诊 × 本地辨证 集成测试 — mock 掉大模型，验证 SSE 事件序列"""

import pathlib
import sys
import uuid
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
import routers.chat as chat_router

engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def _stream_uses_sqlite(monkeypatch):
    """event_stream 内部另起 SessionLocal 直连数据库，测试中同样指向内存 SQLite"""
    monkeypatch.setattr(chat_router, "SessionLocal", SessionLocal)


@pytest.fixture()
def token():
    username = f"chat_{uuid.uuid4().hex[:10]}"
    r = client.post(
        "/api/auth/register",
        json={"username": username, "password": "test123456"},
    )
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def _make_session(token: str) -> int:
    r = client.post(
        "/api/chat/session",
        json={"title": "集成测试"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def _fake_stream_factory(captured: dict):
    async def _fake_stream(messages, system_prompt=None):
        captured["system_prompt"] = system_prompt
        yield {"type": "content", "text": "依据本地结论，您属"}
        yield {"type": "content", "text": "风寒表实证。"}
    return _fake_stream


def test_syndrome_event_precedes_content(monkeypatch, token):
    """正常路径：先推 syndrome，再推 content，最后 done；且提示词含本地结论"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return ["恶寒重", "发热轻", "无汗", "头身疼痛", "鼻塞流涕"]

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "我怕冷，不出汗，浑身疼"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    body = r.text

    assert '"type": "syndrome"' in body
    assert '"type": "content"' in body
    assert '"type": "done"' in body
    # syndrome 必须出现在第一个 content 之前
    assert body.index('"type": "syndrome"') < body.index('"type": "content"')
    # 证型由本地引擎产出（风寒表实证），且提示词被注入结论
    assert "风寒表实证" in body
    assert captured["system_prompt"] is not None
    assert "不得自行诊断" in captured["system_prompt"]
    assert "风寒表实证" in captured["system_prompt"]


def test_extraction_failure_does_not_break_chat(monkeypatch, token):
    """降级路径：抽取失败时仍应有 content 与 done，且不含 syndrome"""
    captured: dict = {}

    async def _boom(messages, vocab):
        raise RuntimeError("抽取服务不可用")

    monkeypatch.setattr(chat_router, "extract_symptoms", _boom)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "你好"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "content"' in r.text
    assert '"type": "done"' in r.text
    # 抽取失败不推送 syndrome，前端侧栏保留上次结果
    assert '"type": "syndrome"' not in r.text
    # 提示词退化为"继续追问"分支
    assert "尚未得出明确结论" in captured["system_prompt"]


def test_no_match_injects_undetermined_prompt(monkeypatch, token):
    """本地引擎无匹配时，提示词应转为继续追问"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return ["与中医无关的症状xyz"]

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "随便说说"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert "尚未得出明确结论" in captured["system_prompt"]


def test_extraction_returning_none_suppresses_syndrome_event(monkeypatch, token):
    """抽取返回 None（真实失败路径：函数内部吞掉异常）时，不应推送 syndrome"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return None

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "你好"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "syndrome"' not in r.text
    assert '"type": "content"' in r.text
    assert '"type": "done"' in r.text
    assert "尚未得出明确结论" in captured["system_prompt"]


def test_empty_but_successful_extraction_still_emits_event(monkeypatch, token):
    """抽取成功但无症状（[]）与抽取失败不同：仍应推送带空列表的 syndrome"""
    captured: dict = {}

    async def _fake_extract(messages, vocab):
        return []

    monkeypatch.setattr(chat_router, "extract_symptoms", _fake_extract)
    monkeypatch.setattr(chat_router, "chat_stream", _fake_stream_factory(captured))

    sid = _make_session(token)
    r = client.post(
        "/api/chat/message",
        json={"session_id": sid, "content": "随便说说"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert '"type": "syndrome"' in r.text
    assert '"symptoms": []' in r.text
    assert '"candidates": []' in r.text
    assert '"type": "done"' in r.text
