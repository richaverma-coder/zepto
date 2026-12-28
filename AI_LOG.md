# AI Log

- **Setup & Environment:** Resolved Windows Defender / OneDrive `venv` blocks by relocating the project to `C:\zepto` and reinstalling Python runtime/dependencies.
- **Data & SQL:** Audited `raw_daily_sales.csv` -> `clean_daily_sales.csv`, corrected `sql/01_weekly_demand.sql` to use `sale_date`, and generated `data/weekly_demand.csv` (6,292 rows).
- **Forecasting & Backtest:** Built `forecast.py` (`outputs/forecast_next4w.csv`) and `backtest.py` (`outputs/backtest.csv`, 360 rows, MAPE 25.65%).
- **Cold-Start & Docs:** Authored `sql/03_cold_start.sql`, `cold_start.py`, `ai/prompt_library.md`, `ai/draft_audit.md`, and `docs/decision_memo.md`.