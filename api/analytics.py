"""Shared, tested metric definitions for REST API and dynamic RAG context."""
from datetime import date, timedelta
import pandas as pd
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from api.models import Order, Product

REVENUE_STATUSES = {"completed", "shipped"}
COLUMNS = ["order_id", "customer_id", "product_id", "order_date", "quantity", "unit_price_cents",
           "unit_cost_cents", "status", "region", "channel", "name", "category"]


def orders_frame(db: Session, days: int | None = None) -> pd.DataFrame:
    stmt = select(Order.order_id, Order.customer_id, Order.product_id, Order.order_date,
                  Order.quantity, Order.unit_price_cents, Order.unit_cost_cents,
                  Order.status, Order.region, Order.channel, Product.name, Product.category).join(
        Product, Product.product_id == Order.product_id)
    if days is not None:
        latest = db.scalar(select(func.max(Order.order_date)))
        if latest:
            stmt = stmt.where(Order.order_date >= latest - timedelta(days=days - 1))
    data = [dict(r) for r in db.execute(stmt).mappings()]
    df = pd.DataFrame(data, columns=COLUMNS)
    if df.empty:
        return df.assign(revenue=0.0, cost=0.0, margin=0.0)
    df["order_date"] = pd.to_datetime(df["order_date"])
    is_revenue = df["status"].isin(REVENUE_STATUSES)
    df["revenue"] = (df["quantity"] * df["unit_price_cents"] / 100).where(is_revenue, 0.0)
    df["cost"] = (df["quantity"] * df["unit_cost_cents"] / 100).where(is_revenue, 0.0)
    df["margin"] = df["revenue"] - df["cost"]
    return df


def overview(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"revenue": 0.0, "gross_profit": 0.0, "gross_margin_pct": 0.0, "orders": 0,
                "units_sold": 0, "aov": 0.0, "return_rate_pct": 0.0, "active_customers": 0,
                "data_as_of": None}
    valid = df[df["status"].isin(REVENUE_STATUSES)]
    revenue = float(valid["revenue"].sum())
    margin = float(valid["margin"].sum())
    order_count = int(len(valid))
    return {"revenue": round(revenue, 2), "gross_profit": round(margin, 2),
            "gross_margin_pct": round(100 * margin / revenue, 2) if revenue else 0.0,
            "orders": order_count, "units_sold": int(valid["quantity"].sum()),
            "aov": round(revenue / order_count, 2) if order_count else 0.0,
            "return_rate_pct": round(100 * int((df["status"] == "returned").sum()) / len(df), 2),
            "active_customers": int(valid["customer_id"].nunique()),
            "data_as_of": df["order_date"].max().date().isoformat()}


def trends(df: pd.DataFrame, granularity: str = "month") -> list[dict]:
    if df.empty:
        return []
    d = df[df["status"].isin(REVENUE_STATUSES)].copy()
    if d.empty:
        return []
    d["period"] = d["order_date"].dt.strftime("%Y-%m" if granularity == "month" else "%Y-%m-%d")
    grouped = d.groupby("period", sort=True).agg(revenue=("revenue", "sum"), orders=("order_id", "count"),
                                                   gross_profit=("margin", "sum")).reset_index()
    for col in ("revenue", "gross_profit"):
        grouped[col] = grouped[col].round(2)
    return grouped.to_dict(orient="records")


def ranked(df: pd.DataFrame, key: str, limit: int = 15) -> list[dict]:
    if df.empty:
        return []
    d = df[df["status"].isin(REVENUE_STATUSES)]
    grouped = d.groupby(key, as_index=False).agg(revenue=("revenue", "sum"), orders=("order_id", "count"),
                                                units=("quantity", "sum"))
    grouped = grouped.sort_values("revenue", ascending=False).head(limit)
    grouped["revenue"] = grouped["revenue"].round(2)
    return grouped.to_dict(orient="records")


def customer_segments(df: pd.DataFrame) -> list[dict]:
    """Simple rule-based RFM-style segmentation; NOT machine-learned clustering."""
    if df.empty:
        return []
    df = df[df["status"].isin(REVENUE_STATUSES)]
    if df.empty:
        return []
    reference = df["order_date"].max()
    agg = df.groupby("customer_id").agg(spend=("revenue", "sum"), frequency=("order_id", "count"),
                                        last_order=("order_date", "max")).reset_index()
    agg["recency"] = (reference - agg["last_order"]).dt.days
    high_spend = float(agg["spend"].quantile(.75))
    median_spend = float(agg["spend"].median())

    def assign(row):
        if row.frequency >= 8 and row.spend >= high_spend and row.recency <= 60:
            return "Champions"
        if row.frequency >= 8 and row.recency <= 90:
            return "Loyal"
        if row.recency > 120 and row.spend >= median_spend:
            return "At Risk"
        if row.recency <= 30:
            return "Recent"
        return "Regular"

    agg["segment"] = agg.apply(assign, axis=1)
    result = agg.groupby("segment", as_index=False).agg(customers=("customer_id", "count"),
                        revenue=("spend", "sum"), average_spend=("spend", "mean"))
    result["revenue"] = result["revenue"].round(2)
    result["average_spend"] = result["average_spend"].round(2)
    return result.sort_values("revenue", ascending=False).to_dict(orient="records")


def product_complements(df: pd.DataFrame, product_id: str, limit: int = 5) -> list[dict]:
    """Co-purchase across customers (not same basket); a transparent baseline."""
    if df.empty:
        return []
    valid = df[df["status"].isin(REVENUE_STATUSES)]
    customers = set(valid.loc[valid["product_id"] == product_id, "customer_id"])
    if not customers:
        return []
    partners = valid[valid["customer_id"].isin(customers) & (valid["product_id"] != product_id)]
    if partners.empty:
        return []
    table = partners.groupby(["product_id", "name"], as_index=False).agg(
        shared_customers=("customer_id", "nunique"))
    return table.sort_values("shared_customers", ascending=False).head(limit).to_dict(orient="records")
