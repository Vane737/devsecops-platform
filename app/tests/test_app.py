import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app import app

c = app.test_client()


def test_health():
    r = c.get("/health")
    assert r.status_code == 200 and r.json["status"] == "ok"


def test_items_crud():
    r = c.post("/api/items", json={"name": "x"})
    assert r.status_code == 201
    assert any(i["name"] == "x" for i in c.get("/api/items").json)


def test_error_endpoint():
    assert c.get("/error").status_code == 500


def test_metrics():
    c.get("/")
    assert b"app_http_requests_total" in c.get("/metrics").data
