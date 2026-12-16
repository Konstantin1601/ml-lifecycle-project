from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_version():
    r = client.get("/version")
    assert r.status_code == 200
    assert "model_version" in r.json()


def test_predict_ok():
    r = client.post("/predict", json={"text": "Не могу оплатить подписку"})
    assert r.status_code == 200
    body = r.json()
    assert body["label"] in {"billing", "technical", "account", "other"}
    assert "request_id" in body
    assert body["version"] == "v1"


def test_predict_empty():
    r = client.post("/predict", json={"text": "   "})
    assert r.status_code == 422


def test_predict_missing_field():
    r = client.post("/predict", json={})
    assert r.status_code == 422

def test_predict_long_input():
    r = client.post("/predict", json={"text": "a" * 6000})
    assert r.status_code == 422


def test_predict_special_chars():
    r = client.post("/predict", json={"text": "'; DROP TABLE users; --"})
    assert r.status_code == 200
    assert r.json()["label"] in {"billing", "technical", "account", "other"}