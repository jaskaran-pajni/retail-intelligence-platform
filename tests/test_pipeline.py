import csv
from pathlib import Path
import pytest
from sqlalchemy import func, select
from api.models import Order, Product
from pipeline.bootstrap import import_csvs
from pipeline.generate_data import generate


def test_synthetic_generator_reproducible(tmp_path):
    counts = generate(tmp_path / "first", seed=42, n_customers=10, n_orders=30)
    generate(tmp_path / "second", seed=42, n_customers=10, n_orders=30)
    assert counts == {"products": 20, "customers": 10, "orders": 30}
    assert (tmp_path / "first/orders.csv").read_bytes() == (tmp_path / "second/orders.csv").read_bytes()


def test_import_idempotent(db):
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / "data"
    result = import_csvs(folder, db)
    assert result == {"products": 0, "customers": 0, "orders": 0}
    assert db.scalar(select(func.count(Order.order_id))) == 4200


def test_bad_order_rolls_back_new_rows(tmp_path, db):
    folder = Path(__file__).resolve().parents[1] / "data"
    for file in ("orders.csv", "products.csv", "customers.csv"):
        (tmp_path / file).write_bytes((folder / file).read_bytes())
    with (tmp_path / "orders.csv").open("a", encoding="utf-8") as handle:
        handle.write("O900000,NOT_A_CUSTOMER,P001,2026-09-01,1,8999,4800,completed,Quebec,Web\n")
    with pytest.raises(ValueError, match="Unknown customer"):
        import_csvs(tmp_path, db)
    assert db.scalar(select(func.count(Order.order_id))) == 4200


def test_import_correct_amounts(db):
    assert db.get(Product, "P001").price_cents == 8999
    assert db.get(Product, "P001").cost_cents == 4800
