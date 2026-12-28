# Zepto SKU-Level Demand Forecasting

## Pipeline Execution
1. `python generate_data.py`
2. `python clean_data.py`
3. `python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv`
4. `python forecast.py`
5. `python run_sql.py sql/02_rank_forecast.sql`
6. `python backtest.py`
7. `python run_sql.py sql/03_cold_start.sql`
8. `python cold_start.py`

## A3 Data-Quality Log
Paste the `=== A3 DATA QUALITY LOG ===` output from `python clean_data.py` here.

## Part B — Top Ranked SKUs (`02_rank_forecast.sql`)
Paste the console output from `python run_sql.py sql/02_rank_forecast.sql` here.

## Part C — Backtest Summary
- Rows: `360`
- MAPE (%): `25.65`
- Within +-15% band (%): `48.89`
- Within +-25% band (%): `66.67`
- 80% band half-width (`abs_error p80`): `175.11`

## Model Card
- **Intended Use:** 4-week SKU-level weekly demand planning and cold-start replenishment estimation.
- **Data & Granularity:** Cleaned daily sales (`sale_date`, `sku_id`, `units`, `price`) aggregated to weekly demand (`6,292` rows), plus `sku_master.csv`.
- **Methodology:** Ensemble of R2 (rolling mean), R4 (trend-adjusted), and R5 (blended recency), evaluated across backtest origins `94`, `113`, and `134`.
- **Limitations:** `25.65%` MAPE indicates elevated volatility on promotional or sparse SKUs; static p80 bands can over-pad low-volume items.
- **Governance:** Track `lower_units`/`upper_units` drift weekly and re-audit cold-start category priors after launch.