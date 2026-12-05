"""CSV -> ACID SQL transaction. Re-running imports skips existing IDs."""
import argparse
import csv
from datetime import date
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.database import Base, create_schema, get_engine, session_factory
from api.models import Customer, Order, Product


def csv_rows(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def import_csvs(folder: Path, db: Session) -> dict[str, int]:
    products = csv_rows(folder / "products.csv")
    customers = csv_rows(folder / "customers.csv")
    orders = csv_rows(folder / "orders.csv")
    existing_products = set(db.scalars(select(Product.product_id)).all())
    existing_customers = set(db.scalars(select(Customer.customer_id)).all())
    existing_orders = set(db.scalars(select(Order.order_id)).all())
    counters = {"products": 0, "customers": 0, "orders": 0}
    seen_products = set(existing_products)
    seen_customers = set(existing_customers)
    seen_orders = set(existing_orders)
    try:
        for p in products:
            if p["product_id"] not in seen_products:
                price, cost = int(p["price_cents"]), int(p["cost_cents"])
                if not (price > 0 and 0 <= cost <= price):
                    raise ValueError(f"Invalid price/cost for {p['product_id']}")
                db.add(Product(product_id=p["product_id"], name=p["name"], category=p["category"],
                               price_cents=price, cost_cents=cost))
                seen_products.add(p["product_id"])
                counters["products"] += 1
        for c in customers:
            if c["customer_id"] not in seen_customers:
                db.add(Customer(customer_id=c["customer_id"], signup_date=date.fromisoformat(c["signup_date"]), region=c["region"]))
                seen_customers.add(c["customer_id"])
                counters["customers"] += 1
        for o in orders:
            if o["order_id"] in seen_orders:
                continue
            if o["customer_id"] not in seen_customers or o["product_id"] not in seen_products:
                raise ValueError(f"Unknown customer/product referenced by {o['order_id']}")
            quantity = int(o["quantity"])
            price, cost = int(o["unit_price_cents"]), int(o["unit_cost_cents"])
            if quantity < 1 or not (price > 0 and 0 <= cost <= price):
                raise ValueError(f"Invalid order amounts for {o['order_id']}")
            if o["status"] not in {"completed", "shipped", "returned", "cancelled"}:
                raise ValueError(f"Unknown order status: {o['status']}")
            db.add(Order(order_id=o["order_id"], customer_id=o["customer_id"], product_id=o["product_id"],
                         order_date=date.fromisoformat(o["order_date"]), quantity=quantity,
                         unit_price_cents=price, unit_cost_cents=cost, status=o["status"],
                         region=o["region"], channel=o["channel"]))
            seen_orders.add(o["order_id"])
            counters["orders"] += 1
        db.commit()
    except Exception:
        db.rollback()
        raise
    return counters


def bootstrap(folder: Path = Path("data"), reset: bool = False):
    engine = get_engine()
    # Only resets this application's tables. A reset is always explicit.
    if reset:
        from api import models  # noqa: F401
        Base.metadata.drop_all(engine)
    create_schema()
    with session_factory()() as db:
        return import_csvs(folder, db)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load CSV data into SQL database (idempotent)")
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--reset", action="store_true", help="DESTRUCTIVE: drop this app's tables first")
    args = parser.parse_args()
    print("Imported rows:", bootstrap(args.data, reset=args.reset))
