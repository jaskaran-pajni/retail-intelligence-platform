"""Time-aware, one-step-ahead model with a held-out final 30-day backtest.

A demo forecast, not a production promise or a causal prediction.
"""
from datetime import timedelta
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


def feature_row(day: pd.Timestamp, history: list[float], start: pd.Timestamp) -> list[float]:
    lag1 = history[-1]
    lag7 = history[-7]
    lag14 = history[-14]
    return [float((day - start).days), float(day.dayofweek), float(day.month),
            float(np.mean(history[-7:])), float(np.mean(history[-28:])),
            float(lag1), float(lag7), float(lag14),
            float(day.dayofweek >= 5)]


def demand_forecast(df: pd.DataFrame, horizon: int = 14) -> dict:
    if df.empty:
        return {"available": False, "reason": "No orders have been imported"}
    data = df[df["status"].isin(["completed", "shipped"])]
    if data.empty:
        return {"available": False, "reason": "No revenue-recognized orders"}
    daily = data.groupby("order_date")["revenue"].sum().sort_index()
    daily = daily.asfreq("D", fill_value=0.0)
    if len(daily) < 100:
        return {"available": False, "reason": "At least 100 days of historical data are required"}
    first = daily.index[0]
    values = daily.to_numpy(dtype=float).tolist()
    X, y = [], []
    for idx in range(28, len(values)):
        X.append(feature_row(daily.index[idx], values[:idx], first))
        y.append(values[idx])
    X, y = np.asarray(X), np.asarray(y)
    test_days = 30
    split = len(y) - test_days
    if split < 40:
        return {"available": False, "reason": "Insufficient training days"}
    model = RandomForestRegressor(n_estimators=60, max_depth=9, min_samples_leaf=3,
                                  random_state=42, n_jobs=1)
    model.fit(X[:split], y[:split])
    predicted = np.maximum(0, model.predict(X[split:]))
    actual = y[split:]
    mae = float(np.mean(np.abs(actual - predicted)))
    # A fair, no-training baseline: previous week's corresponding day's revenue.
    naive = np.asarray([values[idx - 7] for idx in range(28 + split, len(values))])
    naive_mae = float(np.mean(np.abs(actual - naive)))
    model.fit(X, y)
    rolling_values = values.copy()
    forecasts = []
    for i in range(1, horizon + 1):
        day = daily.index[-1] + pd.Timedelta(days=i)
        next_value = max(0.0, float(model.predict([feature_row(day, rolling_values, first)])[0]))
        forecasts.append({"date": day.date().isoformat(), "revenue": round(next_value, 2)})
        rolling_values.append(next_value)
    history = [{"date": d.date().isoformat(), "revenue": round(float(v), 2)}
               for d, v in daily.iloc[-30:].items()]
    return {"available": True, "model": "RandomForestRegressor (lag/rolling/calendar features)",
            "history": history, "forecast": forecasts, "backtest_mae": round(mae, 2),
            "naive_backtest_mae": round(naive_mae, 2), "backtest_days": test_days,
            "beats_naive_baseline": bool(mae < naive_mae),
            "caution": "Synthetic data; forecasts are exploratory. MAE is based on one-step-ahead holdout features, not a recursive multi-step backtest."}
