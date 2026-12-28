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
- Row-count mismatch note: `outputs/forecast_next4w.csv` has 384 rows (96 SKUs x 4 horizon weeks) vs brief target 120 rows (30 SKUs x 4 weeks).
- Note: `forecast_next4w.csv` has no price column; INR value and category share require joining `clean_daily_sales.csv` prices with `sku_master.csv`.

| Rank | SKU ID | SKU Name | Category | Avg Weekly Forecast | Total 4-Week Forecast Units |
|---:|:---|:---|:---|---:|---:|
| 1 | SKU029 | Sugar 1kg | Staples | 1376.02 | 5504.08 |
| 2 | SKU016 | Namkeen Mix 400g | Snacks | 1317.23 | 5268.92 |
| 3 | SKU030 | Ghee 500ml | Staples | 1291.71 | 5166.84 |
| 4 | SKU028 | Toor Dal 1kg | Staples | 1285.46 | 5141.84 |
| 5 | SKU017 | Banana Chips 200g | Snacks | 1088.34 | 4353.36 |
| 6 | SKU022 | Filter Coffee 250g | Beverages | 1018.32 | 4073.28 |
| 7 | SKU018 | Chakli 250g | Snacks | 1010.57 | 4042.28 |
| 8 | SKU025 | Rose Sharbat 750ml | Beverages | 850.39 | 3401.56 |
| 9 | SKU026 | Sunflower Oil 1L | Staples | 773.72 | 3094.88 |
| 10 | SKU019 | Roasted Makhana 100g | Snacks | 769.34 | 3077.36 |
| 11 | SKU031 | Dark Chocolate Gift Box | Sweets | 693.54 | 2774.16 |
| 12 | SKU020 | Masala Peanuts 200g | Snacks | 657.03 | 2628.12 |
| 13 | SKU032 | Sugar-Free Mithai Box | Sweets | 610.38 | 2441.52 |
| 14 | SKU027 | Atta 5kg | Staples | 579.55 | 2318.20 |
| 15 | SKU024 | Coconut Water 200ml | Beverages | 571.17 | 2284.68 |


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
