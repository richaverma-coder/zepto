
## Pipeline Results (Regenerated)
- **Part A (Data & Weekly Demand):** clean_daily_sales.csv = 30,324 rows, 33 SKUs (50 exact duplicates dropped, 12 Rule-4 blanks, 254 total blanks post-Rule-4); weekly_demand.csv = 4,752 SKU-week rows (4,332 active rows with weekly_units > 0 / active_days > 0 across 33 SKUs).
- **Part B (Next 4 Weeks Forecast):** outputs/forecast_next4w.csv = 120 rows (30 SKUs × 4 weeks, week_no 145–148, Diwali on 147, per-SKU price_inr and value_inr, p80 band = 155.73).
- **Part C (Backtest & MAPE):** outputs/backtest.csv = 360 rows (origins 94, 113, 134); model MAPE = **16.57%** vs. baseline/no-uplift MAPE = **16.70%**; festive MAPE = **27.77%**, non-festive MAPE = **8.57%**.
- **Part E3 (Cold Start):** outputs/forecast_cold_start.csv = 12 rows (SKU031–SKU033 × 4 weeks via cold_start.py).
