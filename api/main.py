"""Retail Intelligence REST API. Interactive docs at /docs."""
import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal

import pandas as pd
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from api.analytics import (orders_frame, overview, trends, ranked, customer_segments,
                           product_complements)
from api.database import create_schema, get_db, get_engine
from api.forecast import demand_forecast
from api.models import Event, Order, Product
from api.rag import ask, get_retriever
from api.schemas import AskRequest, EventCreate
from api.security import require_admin, require_event_key
from integrations.cache import get_cached, set_cached
from integrations.graph import graph_complements
from integrations.mongo_events import mirror_event

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_schema()
    yield


app = FastAPI(title="Retail Intelligence Platform", version="1.0.0", lifespan=lifespan,
              description="A portfolio-ready synthetic-data analytics + RAG demonstration.")
origins = [item.strip() for item in os.getenv("CORS_ORIGINS", "http://localhost:8501").split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST"], allow_headers=["*"])


def cached_payload(label: str, db: Session, days: int, builder):
    # Cache key includes last data date and row count, so appending orders changes the key.
    fingerprint = db.execute(select(func.count(Order.order_id), func.max(Order.order_date))).one()
    key = f"retail:v1:{label}:days={days}:count={fingerprint[0]}:last={fingerprint[1]}"
    from_cache = get_cached(key)
    if from_cache is not None:
        return from_cache
    result = builder(orders_frame(db, days))
    set_cached(key, result)
    return result


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        count = db.scalar(select(func.count(Order.order_id)))
        return {"status": "ok", "orders_loaded": int(count or 0), "demo_data": True}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database is unavailable") from exc


@app.get("/api/overview")
def get_overview(days: int = Query(default=180, ge=1, le=10000), db: Session = Depends(get_db)):
    return cached_payload("overview", db, days, overview)


@app.get("/api/trends")
def get_trends(days: int = Query(default=180, ge=1, le=10000),
               granularity: Literal["day", "month"] = "month", db: Session = Depends(get_db)):
    return cached_payload(f"trends:{granularity}", db, days, lambda df: trends(df, granularity))


@app.get("/api/categories")
def get_categories(days: int = Query(default=180, ge=1, le=10000), db: Session = Depends(get_db)):
    return cached_payload("categories", db, days, lambda df: ranked(df, "category", 25))


@app.get("/api/products")
def get_products(days: int = Query(default=180, ge=1, le=10000),
                 limit: int = Query(default=10, ge=1, le=50), db: Session = Depends(get_db)):
    return ranked(orders_frame(db, days), "name", limit)


@app.get("/api/regions")
def get_regions(days: int = Query(default=180, ge=1, le=10000), db: Session = Depends(get_db)):
    return ranked(orders_frame(db, days), "region", 25)


@app.get("/api/channels")
def get_channels(days: int = Query(default=180, ge=1, le=10000), db: Session = Depends(get_db)):
    return ranked(orders_frame(db, days), "channel", 25)


@app.get("/api/segments")
def get_segments(days: int = Query(default=365, ge=1, le=10000), db: Session = Depends(get_db)):
    return customer_segments(orders_frame(db, days))


@app.get("/api/orders")
def get_orders(limit: int = Query(default=50, ge=1, le=200),
               offset: int = Query(default=0, ge=0),
               status: Literal["completed", "shipped", "returned", "cancelled"] | None = None,
               db: Session = Depends(get_db)):
    stmt = select(Order).order_by(Order.order_date.desc(), Order.order_id.desc())
    if status:
        stmt = stmt.where(Order.status == status)
    rows = db.scalars(stmt.offset(offset).limit(limit)).all()
    return [{"order_id": r.order_id, "date": r.order_date.isoformat(),
             "customer_id": r.customer_id, "product_id": r.product_id,
             "status": r.status, "quantity": r.quantity,
             "amount": round(r.quantity * r.unit_price_cents / 100, 2)} for r in rows]


@app.get("/api/forecast")
def get_forecast(horizon: int = Query(default=14, ge=7, le=30), db: Session = Depends(get_db)):
    return demand_forecast(orders_frame(db), horizon)


@app.get("/api/statistics")
def get_statistics(days: int = Query(default=180, ge=1, le=10000), db: Session = Depends(get_db)):
    df = orders_frame(db, days)
    if df.empty:
        return {"days_observed": 0, "average_daily_revenue": 0, "daily_revenue_std": 0, "weekend_daily_mean": 0, "weekday_daily_mean": 0}
    daily = df.groupby("order_date")["revenue"].sum().asfreq("D", fill_value=0.0)
    weekend = daily[daily.index.dayofweek >= 5]
    weekday = daily[daily.index.dayofweek < 5]
    return {"days_observed": len(daily), "average_daily_revenue": round(float(daily.mean()), 2),
            "daily_revenue_std": round(float(daily.std(ddof=1)) if len(daily) > 1 else 0, 2),
            "weekend_daily_mean": round(float(weekend.mean()) if len(weekend) else 0, 2),
            "weekday_daily_mean": round(float(weekday.mean()) if len(weekday) else 0, 2)}


@app.get("/api/recommendations/{product_id}")
def get_recommendations(product_id: str, limit: int = Query(default=5, ge=1, le=20),
                        db: Session = Depends(get_db)):
    if not db.get(Product, product_id):
        raise HTTPException(status_code=404, detail="Unknown product")
    graph_results = graph_complements(product_id, limit)
    if graph_results is not None:
        return {"method": "neo4j_co_customer", "results": graph_results}
    return {"method": "sql_co_customer", "results": product_complements(orders_frame(db), product_id, limit)}


@app.post("/api/ask")
def question_answer(req: AskRequest):
    return ask(req.question, req.top_k)


@app.post("/api/events", dependencies=[Depends(require_event_key)])
def create_event(req: EventCreate, db: Session = Depends(get_db)):
    raw = json.dumps(req.metadata, sort_keys=True, ensure_ascii=True)
    if len(raw) > 1800:
        raise HTTPException(status_code=422, detail="Event metadata exceeds 1800 characters")
    saved = db.get(Event, req.event_id)
    if saved:
        if saved.event_type != req.event_type or saved.customer_id != req.customer_id or saved.metadata_json != raw:
            raise HTTPException(status_code=409, detail="Event ID is already used for different data")
        return {"event_id": req.event_id, "created": False, "idempotent_replay": True}
    db.add(Event(event_id=req.event_id, event_type=req.event_type,
                 customer_id=req.customer_id, metadata_json=raw))
    db.commit()
    mirrored = mirror_event({"event_id": req.event_id, "event_type": req.event_type,
                             "customer_id": req.customer_id, "metadata": req.metadata,
                             "received_at": datetime.now(timezone.utc).isoformat()})
    return {"event_id": req.event_id, "created": True, "mongo_mirrored": mirrored}


@app.post("/api/admin/reindex", dependencies=[Depends(require_admin)])
def reindex():
    get_retriever.cache_clear()
    return {"ok": True, "knowledge_chunks": len(get_retriever().chunks)}


@app.get("/api/admin/system", dependencies=[Depends(require_admin)])
def system_info(db: Session = Depends(get_db)):
    return {"database": get_engine().dialect.name,
            "orders": int(db.scalar(select(func.count(Order.order_id))) or 0),
            "redis_configured": bool(os.getenv("REDIS_URL")),
            "mongodb_configured": bool(os.getenv("MONGODB_URI")),
            "neo4j_configured": bool(os.getenv("NEO4J_URI")),
            "milvus_configured": bool(os.getenv("MILVUS_URI")),
            "ollama_configured": bool(os.getenv("OLLAMA_URL"))}
