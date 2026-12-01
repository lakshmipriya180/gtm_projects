"""Auth is checked before any DB access (see src/api/deps.py), so these run without a live
Postgres — every protected route should 401 without a valid bearer token."""

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_search_rejects_missing_token():
    resp = client.get("/search", params={"q": "bedtime"})
    assert resp.status_code == 401


def test_search_rejects_wrong_token():
    resp = client.get(
        "/search", params={"q": "bedtime"}, headers={"Authorization": "Bearer wrong-token"}
    )
    assert resp.status_code == 401


def test_opportunities_rejects_missing_token():
    assert client.get("/opportunities").status_code == 401


def test_chat_rejects_missing_token():
    assert client.post("/chat", json={"question": "test"}).status_code == 401
