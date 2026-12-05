from api.analytics import orders_frame, overview, ranked
from api.forecast import demand_forecast


def test_forecast_and_backtest(db):
    data = orders_frame(db)
    result = demand_forecast(data, horizon=7)
    assert result["available"] is True
    assert len(result["forecast"]) == 7
    assert len(result["history"]) == 30
    assert result["backtest_mae"] >= 0
    assert result["naive_backtest_mae"] >= 0
    assert all(item["revenue"] >= 0 for item in result["forecast"])


def test_accounting_reconciles(db):
    df = orders_frame(db)
    total = overview(df)
    categories = ranked(df, "category", 25)
    assert abs(total["revenue"] - sum(item["revenue"] for item in categories)) <= .02
    assert total["orders"] == len(df[df["status"].isin(["completed", "shipped"])])


def test_empty_dataset_behavior():
    import pandas as pd
    assert demand_forecast(pd.DataFrame())["available"] is False
