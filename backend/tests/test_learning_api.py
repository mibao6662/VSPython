# -*- coding: utf-8 -*-
"""学习中心/数据大屏 API 测试 — 用内存 SQLite 覆写 get_db，不依赖 MySQL"""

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

# ── 内存 SQLite（StaticPool 保证多请求共享同一库）────────────
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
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

SYMPTOMS = ["恶寒重", "发热轻", "无汗", "头身疼痛", "鼻塞流涕"]  # → 风寒表实证


@pytest.fixture()
def token():
    """每个测试注册一个独立用户，返回其 JWT"""
    username = f"stu_{uuid.uuid4().hex[:10]}"
    r = client.post("/api/auth/register", json={"username": username, "password": "test123456"})
    assert r.status_code == 201, r.text
    return r.json()["access_token"]


def test_favorite_toggle_and_list(token):
    # 收藏
    r = client.post(
        "/api/favorites/toggle",
        json={"item_type": "formula", "item_name": "四君子汤"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["favorited"] is True

    # 列表
    r = client.get("/api/favorites", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["total"] == 1
    assert r.json()["favorites"][0]["item_name"] == "四君子汤"

    # 再 toggle → 取消收藏
    r = client.post(
        "/api/favorites/toggle",
        json={"item_type": "formula", "item_name": "四君子汤"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.json()["favorited"] is False
    assert client.get("/api/favorites", headers={"Authorization": f"Bearer {token}"}).json()["total"] == 0


def test_favorite_rejects_bad_type(token):
    r = client.post(
        "/api/favorites/toggle",
        json={"item_type": "disease", "item_name": "xx"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 422


def test_learning_trace_flow_and_stats(token):
    """登录诊断 → 埋点；favorite → 埋点；traces/me/stats/dashboard 反映计数"""
    # 诊断（登录）→ diagnose 轨迹
    r = client.post(
        "/api/syndrome/diagnose",
        json={"symptoms": SYMPTOMS},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["results"][0]["syndrome"] == "风寒表实证"

    # 收藏 1 次
    client.post(
        "/api/favorites/toggle",
        json={"item_type": "syndrome", "item_name": "风寒表实证"},
        headers={"Authorization": f"Bearer {token}"},
    )

    # 轨迹列表含 diagnose + favorite
    traces = client.get("/api/traces", headers={"Authorization": f"Bearer {token}"}).json()
    actions = {t["action"] for t in traces}
    assert {"diagnose", "favorite"} <= actions

    # 个人统计
    stats = client.get("/api/me/stats", headers={"Authorization": f"Bearer {token}"}).json()
    assert stats["diagnoses"] >= 1
    assert stats["favorites"] == 1
    assert stats["total_traces"] >= 2

    # 数据大屏（公开）：含计数与热门口径
    dash = client.get("/api/dashboard").json()
    assert dash["total_users"] >= 1
    assert dash["diagnoses"] >= 1
    assert "trend" in dash
    assert dash["hot_syndromes"][0]["name"] == "风寒表实证"


def test_dashboard_shape():
    dash = client.get("/api/dashboard").json()
    for key in (
        "total_users", "total_sessions", "total_messages",
        "total_nodes", "total_links", "node_counts",
        "consultations", "diagnoses", "recognitions",
        "trend", "hot_formulas", "hot_herbs", "hot_syndromes",
    ):
        assert key in dash, f"dashboard 缺少字段 {key}"
    assert len(dash["trend"]) == 7  # 近 7 天
