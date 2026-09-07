# -*- coding: utf-8 -*-
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_diagnose_basic():
    r = client.post("/api/syndrome/diagnose", json={"symptoms": ["恶寒重", "发热轻", "无汗"]})
    assert r.status_code == 200
    data = r.json()
    assert "results" in data
    assert data["results"][0]["syndrome"] == "风寒表实证"

def test_diagnose_no_match():
    r = client.post("/api/syndrome/diagnose", json={"symptoms": ["xyz"]})
    assert r.status_code == 200
    assert r.json()["results"] == []
