from __future__ import annotations

from fastapi.testclient import TestClient

from smm_ai.api.server import api

client = TestClient(api)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["dry_run"] is True
    assert "mock" in data["plugins"]["llm"]


def test_trends_endpoint():
    r = client.post("/trends", json={"region": "global", "top_k": 3})
    assert r.status_code == 200
    assert len(r.json()["trends"]) >= 1


def test_auto_run_endpoint():
    r = client.post("/auto/run", json={
        "platforms": ["twitter", "instagram"],
        "region": "global",
        "top_trends": 1,
        "n_per_platform": 1,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["dry_run"] is True
    assert len(body["posts"]) >= 2


def test_analytics_endpoint():
    r = client.get("/analytics")
    assert r.status_code == 200
    assert "rows" in r.json()
