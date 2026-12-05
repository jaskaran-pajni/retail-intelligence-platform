# Demand forecasting methodology

The experimental revenue forecast uses a Random Forest Regressor trained on daily recognized order revenue. Inputs include linear time index, weekday, month, 1-day/7-day/14-day revenue lags, 7-day and 28-day rolling means, and a weekend indicator.

To reduce leakage, the last 30 training days are held out in chronological order for one-step-ahead backtesting. The result is compared with a seasonal naive baseline that predicts the value from seven days earlier. Both mean absolute errors (MAE) are reported in Canadian dollars.

After evaluation, the model is refit on all observed history and used iteratively to forecast future daily revenue. Recursive forecasts can accumulate errors; the one-step backtest MAE is not a valid estimate of multi-step forecast uncertainty. Predictions are demonstration outputs on synthetic data, not verified business forecasts.

The data does not contain marketing campaigns, stock-outs, economic changes, customer demographics, macroeconomic variables, weather or live sales feeds. The forecasting model should not be used for operational procurement without data validation and stronger backtesting.
