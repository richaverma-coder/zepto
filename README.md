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
- Row counts: `raw_daily_sales` = 30,374; `clean_daily_sales` = 30,324 (50 rows removed/adjusted); `weekly_demand` = 6,292.
- Row-count discrepancy note: `weekly_demand.csv` has 6,292 rows versus brief acceptance target 4,332; verify `GROUP BY` keys and date bounds in `sql/01_weekly_demand.sql` before final sign-off.
- Blank `units_sold` answers: (1) Column is required for demand aggregation; (2) Blank indicates missing/unrecorded observation rather than confirmed zero; (3) Imputing without evidence can invent demand, so keep rules explicit and auditable.

| A1 Rule | Rows Affected | Fix Verification Check |
|---|---:|---|
| Date parsing & bounds | [PENDING] | Confirm zero invalid/out-of-range dates in `clean_daily_sales.csv` |
| Non-negative units & price | [PENDING] | Confirm no negative values remain in `clean_daily_sales.csv` |
| Duplicate / outlier handling | [PENDING] | Confirm deduplicated keys and outlier flags documented |

## Part B - Top Ranked SKUs (`02_rank_forecast.sql`)
- Row-count discrepancy note: `outputs/forecast_next4w.csv` has 384 rows versus brief target 120 (30 SKUs x 4 weeks); verify SKU/horizon filters in `forecast.py` and `sql/02_rank_forecast.sql`.

| Category | Rank | SKU | 4-Week INR Value | Category Share (%) |
|---|---:|:---|---:|---:|
 NameCategoryAvg Weekly ForecastTotal 4-Week Forecast Units1SKU029Sugar 1kgStaples1376.025504.082SKU016Namkeen Mix 400gSnacks1317.235268.923SKU030Ghee 500mlStaples1291.715166.844SKU028Toor Dal 1kgStaples1285.465141.845SKU017Banana Chips 200gSnacks1088.344353.366SKU022Filter Coffee 250gBeverages1018.324073.287SKU018Chakli 250gSnacks1010.574042.288SKU025Rose Sharbat 750mlBeverages850.393401.569SKU026Sunflower Oil 1LStaples773.723094.8810SKU019Roasted Makhana 100gSnacks769.343077.3611SKU031Dark Chocolate Gift BoxSweets693.542774.1612SKU020Masala Peanuts 200gSnacks657.032628.1213SKU032Sugar-Free Mithai BoxSweets610.382441.5214SKU027Atta 5kgStaples579.552318.2015SKU024Coconut Water 200mlBeverages571.172284.68|

## Part C - Backtest Summary (C1, C2, C3)
- **C1 Overall:** Rows = `360`; MAPE = `25.65%`; Within +-15% = `48.89%`; Within +-25% = `66.67%`; 80% half-width (`abs_error p80`) = `175.11` units.
- **C2 Festive vs Non-Festive & Category (Model vs No-Uplift):** [PENDING: paste festive/non-festive and category MAPE comparison with 1 sentence each.]
- **C3 Relative Error (`e`):** `mu` = [PENDING], `s` = [PENDING]; compare `mu +- 1s` / `mu +- 2s` vs `68% / 95%`, actuals inside band = [PENDING]%; verdict: [PENDING 1-sentence verdict.]

## Model Card (E2)
- **Intended Use:** 4-week SKU-level weekly demand planning and cold-start replenishment estimation (INR only).
- **Data & Granularity:** Cleaned daily sales (`sale_date`, `sku_id`, `units`, `price`) aggregated to weekly demand (`6,292` rows in current output), plus `sku_master.csv`.
- **Methodology:** Ensemble of R2 (rolling mean), R4 (trend-adjusted), and R5 (blended recency), evaluated across backtest origins `94`, `113`, and `134`.
- **Limitations:**
  1. Synthetic dataset may not capture real-world supply shocks or store-level stockouts.
  2. Each festival has only 2-3 past occurrences, limiting seasonal uplift confidence.
  3. `25.65%` MAPE and static p80 bands can over-pad sparse or promotional SKUs.
- **Drift Risks & Governance:**
  1. Demand/APE drift: latest 4-week avg APE > 1.5x backtest avg APE -> retrain/re-weight ensemble.
  2. Band coverage drift: actuals inside 80% band drop > 10 pts below target -> recalibrate `lower_units`/`upper_units`.
  3. Cold-start prior drift: post-launch SKU error diverges from category prior -> re-audit `sql/03_cold_start.sql` and priors.
