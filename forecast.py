#!/usr/bin/env python3
"""Daily sales forecasting: linear trend x weekday x month seasonality (stdlib only).

Model: revenue(t) = trend(t) * weekday_index * month_index, fitted on daily revenue.
Validated with a 92-day backtest (train on data before the test window, MAPE reported).
Writes output/forecast.csv (next 90 days) and output/metrics.json.
"""
import csv, json, math
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'daily_sales.csv'
OUT = ROOT / 'output'; OUT.mkdir(exist_ok=True)

rows = []
with open(DATA, newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        rows.append({'date': date.fromisoformat(r['date']), 'orders': int(r['orders']), 'revenue': float(r['revenue_inr'])})

def fit(train):
    n = len(train)
    xs = list(range(n)); ys = [r['revenue'] for r in train]
    mx = sum(xs) / n; my = sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    intercept = my - slope * mx
    wd_sum, wd_n = [0.0] * 7, [0] * 7
    mo_sum, mo_n = [0.0] * 13, [0] * 13
    for i, r in enumerate(train):
        ratio = r['revenue'] / (intercept + slope * i)
        wd_sum[r['date'].weekday()] += ratio; wd_n[r['date'].weekday()] += 1
        mo_sum[r['date'].month] += ratio; mo_n[r['date'].month] += 1
    wd_idx = [wd_sum[i] / wd_n[i] for i in range(7)]
    mo_idx = [0.0] + [mo_sum[m] / mo_n[m] for m in range(1, 13)]
    avg_idx = sum(wd_idx) / 7
    wd_idx = [x / avg_idx for x in wd_idx]
    mo_avg = sum(mo_idx[1:]) / 12
    mo_idx = [0.0] + [x / mo_avg for x in mo_idx[1:]]
    return {'intercept': intercept, 'slope': slope, 'wd': wd_idx, 'mo': mo_idx, 'n': n}

def predict(model, t, d):
    return (model['intercept'] + model['slope'] * t) * model['wd'][d.weekday()] * model['mo'][d.month]

# --- backtest: last 92 days held out
TEST = 92
train, test = rows[:-TEST], rows[-TEST:]
m = fit(train)
errs = [abs(predict(m, len(train) + i, r['date']) - r['revenue']) / r['revenue'] for i, r in enumerate(test)]
mape = 100 * sum(errs) / len(errs)

# --- final fit on all data, forecast next 90 days
full = fit(rows)
avg_basket = sum(r['revenue'] for r in rows) / sum(r['orders'] for r in rows)
last = rows[-1]['date']
forecast = []
for i in range(1, 91):
    d = last + timedelta(days=i)
    rev = predict(full, len(rows) + i - 1, d)
    forecast.append({'date': d.isoformat(), 'predicted_revenue_inr': round(rev), 'predicted_orders': round(rev / avg_basket)})

with open(OUT / 'forecast.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['date', 'predicted_revenue_inr', 'predicted_orders']); w.writeheader(); w.writerows(forecast)

metrics = {'backtest_days': TEST, 'backtest_mape_pct': round(mape, 2),
           'train_rows': len(rows), 'forecast_days': len(forecast),
           'forecast_total_revenue_inr': sum(f['predicted_revenue_inr'] for f in forecast),
           'avg_daily_revenue_last_90d_inr': round(sum(r['revenue'] for r in rows[-90:]) / 90)}
(OUT / 'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
print(json.dumps(metrics, indent=2))
