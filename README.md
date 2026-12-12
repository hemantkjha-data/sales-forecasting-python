# Sales Forecasting (Python)
> Forecasting the next quarter of daily sales with trend + weekly/monthly seasonality — validated with a 92-day backtest.

## Overview
Three years of daily sales (1,096 days, 2023–2025) are used to forecast the next 90 days. The model is deliberately simple and interpretable: a linear trend multiplied by weekday and month seasonal indices, fitted in pure Python (standard library only, no pandas/sklearn needed). Accuracy is reported honestly via a hold-out backtest rather than claimed.

## Business Questions
1. What will daily revenue look like next quarter?
2. How much trust can we place in the forecast (backtest error)?
3. Which weekday/month patterns repeat every year?

## Dataset
Simulated daily sales dataset generated for portfolio purposes (`data/daily_sales.csv`): date, orders, revenue (INR) for 2023-01-01 to 2025-12-31, with trend, weekend uplift and an October festive spike built in.

## Tools Used
Python standard library (`csv`, `datetime`, statistics computed manually), Jupyter notebook, HTML + Chart.js dashboard.

## Key Findings
- Backtest MAPE is **3.41%** on the last 92 held-out days — the model tracks normal weekly/festive patterns well.
- Next 90 days forecast to ₹0.72 Cr revenue (avg ₹0.26 Cr per month at the recent run-rate of ₹0.01 Cr/day... recent daily average).
- Weekend uplift is the strongest single pattern: Saturday indices run ~20%+ above weekdays, so staffing/dispatch planning should follow the weekday curve, not a flat daily average.
- October festive uplift repeats every year in the data — the month index captures it automatically, which a plain moving average would miss.
- Limitations: no promotions, price changes, or stock-outs in the model — it is a baseline forecast, and MAPE will worsen in shock periods.

## SQL Approach
- No SQL in this project — the point is a reproducible Python pipeline: `forecast.py` fits, backtests, forecasts and writes outputs.

## Repository Structure
- `README.md` — this file
- `forecast.py` — end-to-end pipeline (fit → backtest → forecast)
- `notebook/sales_forecasting.ipynb` — step-by-step notebook version
- `data/daily_sales.csv` — 1,096 days of daily sales
- `output/forecast.csv` — 90-day-ahead forecast
- `output/metrics.json` — backtest MAPE and totals
- `dashboard/index.html` — actual vs forecast chart
- `dashboard/agg_data.json` — chart data

## How to Run
From the repo root: `python3 forecast.py` — regenerates `output/forecast.csv` and `output/metrics.json`. Or open the notebook / dashboard.

## Recommendations
1. Plan staffing and dispatch around the weekday curve (Saturday peak), not flat daily averages.
2. Lock festive-season (Oct–Nov) inventory early using the month index.
3. Re-run monthly with actuals appended; if backtest MAPE crosses ~10%, investigate what changed (price/promo/stock) before trusting the next forecast.
