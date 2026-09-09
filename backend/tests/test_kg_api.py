# -*- coding: utf-8 -*-
"""知识图谱 API 测试 — 用 monkeypatch 隔离 DB，只验证路由/序列化/错误码"""

import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from algorithms import graph_algo
from main import app

client = TestClient(app)

STATS_FIXTURE = {
    "node_counts": {"herb": 8, "formula": 3, "disease": 1, "symptom": 1},
    "relation_counts": {"表现为": 1, "对应方剂": 1, "组成药方（君）": 4},
    "total_nodes": 13,
    "total_links": 18,
    "top_degree": [
        {"name": "人参", "label": "herb", "degree": 4, "centrality": 0.3333},
    ],
}

SIMILAR_FIXTURE = {
    "formula": "四君子汤",
    "top_k": 2,
    "results": [
        {"name": "八珍汤", "similarity": 0.5, "shared_herbs": ["人参", "白术", "茯苓", "甘草"]},
    ],
}


def test_graph_stats_ok(monkeypatch):
    monkeypatch.setattr(graph_algo, "get_stats", lambda db: STATS_FIXTURE)
    r = client.get("/api/kg/stats")
    assert r.status_code == 200
    data = r.json()
    assert data["total_nodes"] == 13
    assert data["node_counts"]["herb"] == 8
    assert data["top_degree"][0]["name"] == "人参"
    assert isinstance(data["top_degree"][0]["centrality"], float)


def test_similar_formula_ok(monkeypatch):
    monkeypatch.setattr(graph_algo, "get_similar_formulas", lambda db, name, top_k=5: SIMILAR_FIXTURE)
    r = client.get("/api/kg/similar-formula/%E5%9B%9B%E5%90%9B%E5%AD%90%E6%B1%A4?top_k=2")
    assert r.status_code == 200
    data = r.json()
    assert data["formula"] == "四君子汤"
    assert data["results"][0]["name"] == "八珍汤"
    assert data["results"][0]["similarity"] == 0.5


def test_similar_formula_not_found(monkeypatch):
    monkeypatch.setattr(graph_algo, "get_similar_formulas", lambda db, name, top_k=5: None)
    r = client.get("/api/kg/similar-formula/%E4%B8%8D%E5%AD%98%E5%9C%A8")
    assert r.status_code == 404
    assert "方剂不存在" in r.json()["detail"]


def test_similar_formula_top_k_range():
    """top_k 越界应被 422 拒绝（Query ge/le 校验，无需 DB）"""
    r = client.get("/api/kg/similar-formula/%E5%9B%9B%E5%90%9B%E5%AD%90%E6%B1%A4?top_k=0")
    assert r.status_code == 422
