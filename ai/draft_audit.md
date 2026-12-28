# Draft Audit (D2)

| Check | Finding | Action Taken |
| :--- | :--- | :--- |
| Schema mismatch | Initial SQL referenced `date`, whereas `clean_daily_sales.csv` uses `sale_date`. | Updated `sql/01_weekly_demand.sql` to group by `strftime('%Y-W%W', sale_date)`. |
| Environment / AV block | Defender blocked `venv\Scripts\python.exe` inside OneDrive and required runtime reinstall. | Moved project to `C:\zepto`, recreated `venv`, and re-ran `clean_data.py` + `run_sql.py`. |
| Uncertainty band | Point forecasts alone hide variance (`MAPE 25.65%`, `p80 = 175.11`). | Appended `lower_units` and `upper_units` to `outputs/forecast_next4w.csv` from `outputs/backtest.csv`. |
| Cold-start coverage | New/sparse SKUs lack 4-week rolling history for R2/R4/R5. | Added `sql/03_cold_start.sql` and `cold_start.py` to fall back to category/peer priors. |