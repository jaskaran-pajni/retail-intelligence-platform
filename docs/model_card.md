# Model card: daily recognized-revenue forecast

**Intended use:** exploratory visualization and demonstration of supervised forecasting methodology on synthetic retail data. **Not intended for:** purchasing decisions, financial forecasts, operational promises, or customer-level decisions.

**Training target:** daily total recognized revenue (CAD) from completed/shipped synthetic orders. Days with no eligible orders are zero-filled within observed date range.

**Features:** time step, weekday, month, weekend flag, yesterday's revenue, last week's same-day revenue, 14-day lag, seven-day rolling average, 28-day rolling average. All historical features are formed from values before the target day.

**Model:** `sklearn.ensemble.RandomForestRegressor` with 60 trees, max depth 9, min leaf size 3, random state 42.

**Evaluation:** final 30 observations held out chronologically for one-step-ahead prediction; mean absolute error (MAE) compared with a one-week seasonal naive benchmark. After evaluation, the final model is fitted on all observed rows for recursive future forecasting.

**Sample evaluation from seed 42 dataset:**

| Metric | Result |
|---|---:|
| Random forest one-step holdout MAE | CAD 193.25 |
| One-week seasonal naive holdout MAE | CAD 247.66 |
| Holdout observations | 30 daily values |

**Limitations:** One-step-ahead holdout uses realized past values for each holdout row, whereas future multi-day predictions recursively use earlier predicted values. Thus these evaluation errors cannot be interpreted as validated multi-step forecast error estimates. There is only one train/test split, no backtest confidence intervals and no monitoring or model governance.

**Data quality:** No real data or individual identities are used. Demonstration values change if the seed, generator logic or dataset changes.
