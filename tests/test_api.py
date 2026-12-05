import pytest
from api.models import Event, Order
from sqlalchemy import func, select


def test_health_and_dashboard(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["orders_loaded"] == 4200
    summary = client.get("/api/overview?days=10000")
    assert summary.status_code == 200
    data = summary.json()
    assert data["revenue"] > 0
    assert 0 <= data["return_rate_pct"] <= 100
    assert data["gross_profit"] <= data["revenue"]
    assert data["data_as_of"] == "2026-10-31"


def test_invalid_query_parameters(client):
    assert client.get("/api/overview?days=0").status_code == 422
    assert client.get("/api/trends?granularity=minute").status_code == 422
    assert client.get("/api/forecast?horizon=120").status_code == 422
    assert client.get("/api/orders?limit=10000").status_code == 422


def test_segments_and_products(client):
    segments = client.get("/api/segments").json()
    assert segments and sum(s["customers"] for s in segments) > 0
    products = client.get("/api/products").json()
    assert len(products) <= 10
    assert products[0]["revenue"] >= products[-1]["revenue"]
    recommendation = client.get("/api/recommendations/P001")
    assert recommendation.status_code == 200
    assert recommendation.json()["method"] == "sql_co_customer"
    assert client.get("/api/recommendations/NOTREAL").status_code == 404


def test_trends_and_statistics(client):
    trends = client.get("/api/trends?days=10000&granularity=month").json()
    assert len(trends) >= 15
    assert all("period" in item and "revenue" in item for item in trends)
    stats = client.get("/api/statistics").json()
    assert stats["days_observed"] > 0
    assert stats["average_daily_revenue"] > 0


def test_orders_filter(client):
    orders = client.get("/api/orders?limit=10&status=returned").json()
    assert len(orders) == 10
    assert all(x["status"] == "returned" for x in orders)


def test_rag_offline(client, monkeypatch):
    monkeypatch.delenv("OLLAMA_URL", raising=False)
    response = client.post("/api/ask", json={"question": "How is return rate calculated?"})
    assert response.status_code == 200
    data = response.json()
    assert data["mode"] == "extractive"
    assert data["sources"]
    assert "kpi_definitions.md" in {item["source"] for item in data["sources"]}
    assert "[kpi_definitions.md]" in data["answer"]


def test_admin_disabled_without_secret(client, monkeypatch):
    monkeypatch.delenv("ADMIN_API_KEY", raising=False)
    assert client.get("/api/admin/system").status_code == 403
    assert client.post("/api/admin/reindex").status_code == 403


def test_idempotent_event(client, db, monkeypatch):
    monkeypatch.setenv("EVENT_API_KEY", "local-test-key")
    payload = {"event_id": "test-event-001", "event_type": "search", "customer_id": "C0001",
               "metadata": {"query": "electronics"}}
    hdr = {"X-Event-Key": "local-test-key"}
    assert client.post("/api/events", json=payload).status_code == 403
    first = client.post("/api/events", json=payload, headers=hdr)
    assert first.status_code == 200 and first.json()["created"] is True
    second = client.post("/api/events", json=payload, headers=hdr)
    assert second.status_code == 200 and second.json()["idempotent_replay"] is True
    assert db.scalar(select(func.count(Event.event_id))) == 1
    payload["metadata"] = {"query": "books"}
    assert client.post("/api/events", json=payload, headers=hdr).status_code == 409
