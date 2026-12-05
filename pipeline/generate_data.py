"""Generate reproducible, EXPLICITLY SYNTHETIC retail demo data.

Replace the CSVs with authorized, similarly structured data for a real project.
"""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path
import numpy as np

CATALOG = [
    ("P001", "Wireless Headphones", "Electronics", 8999, 4800),
    ("P002", "Bluetooth Speaker", "Electronics", 5499, 2700),
    ("P003", "Mechanical Keyboard", "Electronics", 11999, 6500),
    ("P004", "USB-C Hub", "Electronics", 3999, 1750),
    ("P005", "Smart Watch", "Electronics", 16999, 10600),
    ("P006", "Desk Lamp", "Home", 3499, 1500),
    ("P007", "Cotton Throw Blanket", "Home", 4599, 2100),
    ("P008", "Ceramic Mug Set", "Home", 2999, 1250),
    ("P009", "Air Purifier", "Home", 14999, 9400),
    ("P010", "Storage Organizer", "Home", 2499, 1050),
    ("P011", "Yoga Mat", "Fitness", 3299, 1340),
    ("P012", "Resistance Bands", "Fitness", 1999, 700),
    ("P013", "Running Belt", "Fitness", 2299, 900),
    ("P014", "Foam Roller", "Fitness", 2799, 1150),
    ("P015", "Water Bottle", "Fitness", 1899, 600),
    ("P016", "Notebook Set", "Office", 1599, 570),
    ("P017", "Ergonomic Mousepad", "Office", 2199, 800),
    ("P018", "Planner", "Office", 1999, 680),
    ("P019", "Desk Stand", "Office", 4999, 2200),
    ("P020", "Monitor Riser", "Office", 6499, 2950),
]
REGIONS = ["Quebec", "Ontario", "British Columbia", "Alberta", "Atlantic"]


def write_csv(path: Path, columns: list[str], records: list[dict]):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)


def generate(folder: Path, seed: int = 42, n_customers: int = 240, n_orders: int = 4200):
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    start = date(2025, 1, 1)
    end = date(2026, 10, 31)
    date_count = (end - start).days + 1
    days = [start + timedelta(days=i) for i in range(date_count)]
    weights = []
    for i, day in enumerate(days):
        weekday_boost = 1.2 if day.weekday() in (4, 5, 6) else 0.85
        seasonal_boost = 1.9 if day.month in (11, 12) else (1.20 if day.month in (6, 7) else 1)
        trend_boost = 0.8 + 0.5 * (i / date_count)
        weights.append(weekday_boost * seasonal_boost * trend_boost)
    probs = np.array(weights, dtype=float)
    probs /= probs.sum()
    chosen_dates = rng.choice(date_count, size=n_orders, replace=True, p=probs)
    chosen_dates.sort()

    products = [dict(product_id=pid, name=name, category=cat,
                     price_cents=price, cost_cents=cost)
                for pid, name, cat, price, cost in CATALOG]
    customers = []
    customer_regions = {}
    for i in range(n_customers):
        cid = f"C{i+1:04d}"
        region = str(rng.choice(REGIONS, p=[.37, .32, .13, .12, .06]))
        customers.append(dict(customer_id=cid, signup_date=str(start - timedelta(days=int(rng.integers(0, 260)))), region=region))
        customer_regions[cid] = region
    # Intentional uneven buying propensities; produces interesting customer segments.
    customer_prob = rng.lognormal(mean=0, sigma=0.85, size=n_customers)
    customer_prob = customer_prob / customer_prob.sum()
    product_prob = rng.dirichlet(np.full(len(products), 1.65))

    orders = []
    for i, index in enumerate(chosen_dates):
        cid = f"C{int(rng.choice(n_customers, p=customer_prob))+1:04d}"
        pidx = int(rng.choice(len(products), p=product_prob))
        p = products[pidx]
        qty = int(rng.choice([1, 2, 3, 4], p=[.72, .20, .065, .015]))
        status = str(rng.choice(["completed", "shipped", "returned", "cancelled"], p=[.82, .09, .055, .035]))
        orders.append(dict(order_id=f"O{i+1:06d}", customer_id=cid, product_id=p["product_id"],
                           order_date=str(days[int(index)]), quantity=qty,
                           unit_price_cents=p["price_cents"], unit_cost_cents=p["cost_cents"],
                           status=status, region=customer_regions[cid],
                           channel=str(rng.choice(["Web", "Mobile", "Marketplace"], p=[.52, .34, .14]))))
    write_csv(folder / "products.csv", list(products[0]), products)
    write_csv(folder / "customers.csv", list(customers[0]), customers)
    write_csv(folder / "orders.csv", list(orders[0]), orders)
    return {"products": len(products), "customers": len(customers), "orders": len(orders)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic retail demo data")
    parser.add_argument("--out", type=Path, default=Path("data"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--orders", type=int, default=4200)
    args = parser.parse_args()
    print(generate(args.out, seed=args.seed, n_orders=args.orders))
