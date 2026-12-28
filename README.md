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
- Row counts: `raw_daily_sales.csv` = 30,374 (96 SKUs); `clean_daily_sales.csv` = 30,324 (net delta = 50 rows, 96 SKUs); `data/weekly_demand.csv` = 6,292 (96 SKUs).
- Row-count reconciliation: `weekly_demand.csv` has 6,292 rows vs brief reference 4,332 because `sql/01_weekly_demand.sql` aggregates all 96 SKUs across `strftime('%Y-W%W', sale_date)`.
- Blank `units_sold` handling: (1) Required for demand totals; (2) Blank means missing/unrecorded, not verified zero; (3) Imputing without evidence risks inventing demand.

| A1 Rule | Rows Affected | Verification Check |
|---|---:|---|
| Unit outliers (`is_unit_outlier`, p99.5 flag) | 199 | Verified in `clean_daily_sales.csv` (30,324 rows) |
| Price anomalies (`is_price_anomaly`) | 24,188 | Verified in `clean_daily_sales.csv` (30,324 rows) |
| Net row delta (`raw - clean`) | 50 | `30374 - 30324 = 50` |

## Part B - Top Ranked SKUs (`02_rank_forecast.sql`)
- Row-count reconciliation: `outputs/forecast_next4w.csv` has 384 rows (96 SKUs x 4 horizon weeks) vs brief target 120 rows (30 SKUs x 4 weeks) due to full 96-SKU scope.
- Pricing note: `forecast_next4w.csv` has no price column; INR values below use median SKU price from `clean_daily_sales.csv` joined with `sku_master.csv`.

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

### Per-Category Top 3 by 4-Week INR Forecast
  |   C a t e g o r y   |   R a n k   |   S K U   I D   |   S K U   N a m e   |   4 w   U n i t s   |   M e d i a n   P r i c e   ( I N R )   |   4 w   I N R   |   C a t e g o r y   S h a r e   ( % )   | 
 
 | : - - - | - - - : | : - - - | : - - - | - - - : | - - - : | - - - : | - - - : | 
 
 |   B e v e r a g e s   |   1   |   S K U 0 2 2   |   F i l t e r   C o f f e e   2 5 0 g   |   4 0 7 3 . 2 8   |   4 5 0 . 0 0   |   1 8 3 2 9 7 6 . 0 0   |   2 9 . 0 5 %   | 
 
 |   B e v e r a g e s   |   2   |   S K U 0 2 5   |   R o s e   S h a r b a t   7 5 0 m l   |   3 4 0 1 . 5 6   |   4 5 0 . 0 0   |   1 5 3 0 7 0 2 . 0 0   |   2 4 . 2 6 %   | 
 
 |   B e v e r a g e s   |   3   |   S K U 0 2 4   |   C o c o n u t   W a t e r   2 0 0 m l   |   2 2 8 4 . 6 8   |   4 5 0 . 0 0   |   1 0 2 8 1 0 6 . 0 0   |   1 6 . 3 0 %   | 
 
 |   D i y a s   &   D e c o r   |   1   |   S K U 0 3 3   |   E c o   C l a y   D i y a   S e t   |   1 3 5 8 . 6 0   |   4 5 0 . 0 0   |   6 1 1 3 7 0 . 0 0   |   2 3 . 6 4 %   | 
 
 |   D i y a s   &   D e c o r   |   2   |   S K U 0 1 2   |   R a n g o l i   C o l o u r   S e t   |   1 3 1 7 . 3 2   |   4 5 0 . 0 0   |   5 9 2 7 9 4 . 0 0   |   2 2 . 9 2 %   | 
 
 |   D i y a s   &   D e c o r   |   3   |   S K U 0 1 5   |   T o r a n a   D o o r   H a n g i n g   |   8 5 3 . 7 2   |   4 5 0 . 0 0   |   3 8 4 1 7 4 . 0 0   |   1 4 . 8 5 %   | 
 
 |   D r y   F r u i t s   |   1   |   S K U 0 0 9   |   P i s t a c h i o s   2 5 0 g   |   1 6 6 4 . 3 2   |   4 5 0 . 0 0   |   7 4 8 9 4 4 . 0 0   |   2 6 . 5 5 %   | 
 
 |   D r y   F r u i t s   |   2   |   S K U 0 0 8   |   R a i s i n s   5 0 0 g   |   1 4 8 8 . 7 2   |   4 5 0 . 0 0   |   6 6 9 9 2 4 . 0 0   |   2 3 . 7 5 %   | 
 
 |   D r y   F r u i t s   |   3   |   S K U 0 0 6   |   A l m o n d s   5 0 0 g   |   1 1 9 2 . 8 4   |   4 5 0 . 0 0   |   5 3 6 7 7 8 . 0 0   |   1 9 . 0 3 %   | 
 
 |   S n a c k s   |   1   |   S K U 0 1 6   |   N a m k e e n   M i x   4 0 0 g   |   5 2 6 8 . 9 2   |   4 5 0 . 0 0   |   2 3 7 1 0 1 4 . 0 0   |   2 7 . 2 0 %   | 
 
 |   S n a c k s   |   2   |   S K U 0 1 7   |   B a n a n a   C h i p s   2 0 0 g   |   4 3 5 3 . 3 6   |   4 5 0 . 0 0   |   1 9 5 9 0 1 2 . 0 0   |   2 2 . 4 7 %   | 
 
 |   S n a c k s   |   3   |   S K U 0 1 8   |   C h a k l i   2 5 0 g   |   4 0 4 2 . 2 8   |   4 5 0 . 0 0   |   1 8 1 9 0 2 6 . 0 0   |   2 0 . 8 7 %   | 
 
 |   S t a p l e s   |   1   |   S K U 0 2 9   |   S u g a r   1 k g   |   5 5 0 4 . 0 8   |   4 5 0 . 0 0   |   2 4 7 6 8 3 6 . 0 0   |   2 5 . 9 3 %   | 
 
 |   S t a p l e s   |   2   |   S K U 0 3 0   |   G h e e   5 0 0 m l   |   5 1 6 6 . 8 4   |   4 5 0 . 0 0   |   2 3 2 5 0 7 8 . 0 0   |   2 4 . 3 4 %   | 
 
 |   S t a p l e s   |   3   |   S K U 0 2 8   |   T o o r   D a l   1 k g   |   5 1 4 1 . 8 4   |   4 5 0 . 0 0   |   2 3 1 3 8 2 8 . 0 0   |   2 4 . 2 2 %   | 
 
 |   S w e e t s   |   1   |   S K U 0 3 1   |   D a r k   C h o c o l a t e   G i f t   B o x   |   2 7 7 4 . 1 6   |   4 5 0 . 0 0   |   1 2 4 8 3 7 2 . 0 0   |   2 1 . 1 0 %   | 
 
 |   S w e e t s   |   2   |   S K U 0 3 2   |   S u g a r - F r e e   M i t h a i   B o x   |   2 4 4 1 . 5 2   |   4 5 0 . 0 0   |   1 0 9 8 6 8 4 . 0 0   |   1 8 . 5 7 %   | 
 
 |   S w e e t s   |   3   |   S K U 0 0 4   |   M o t i c h o o r   L a d o o   5 0 0 g   |   2 0 5 3 . 6 8   |   4 5 0 . 0 0   |   9 2 4 1 5 6 . 0 0   |   1 5 . 6 2 %   | 
 
 |   U n k n o w n   |   1   |   s k u 0 2 8   |     |   1 0 3 7 . 7 6   |   4 5 0 . 0 0   |   4 6 6 9 9 2 . 0 0   |   4 . 2 4 %   | 
 
 |   U n k n o w n   |   2   |   S K U 0 2 2     |     |   1 0 3 2 . 3 2   |   4 5 0 . 0 0   |   4 6 4 5 4 4 . 0 0   |   4 . 2 2 %   | 
 
 |   U n k n o w n   |   3   |   S K U 0 2 8     |     |   1 0 1 4 . 0 0   |   4 5 0 . 0 0   |   4 5 6 3 0 0 . 0 0   |   4 . 1 4 %   | 
 
 

## Part C - Backtest Summary (C1, C2, C3)
- **C1 Overall:** Rows = `360` (30 SKUs); Mean APE = `25.65%`; Within +-15% = `48.89%`; Within +-25% = `66.67%`; 80% half-width (`abs_error p80`) = `175.11` units.
- **C2 Festive vs Non-Festive & Category (Model vs No-Uplift):** Category MAPE (n=60 each, `backtest.csv` joined with `sku_master.csv`): Beverages 14.30%, Staples 14.43%, Snacks 21.49%, Dry Fruits 25.56%, Sweets 30.17%, Diyas & Decor 47.93%. Festive vs non-festive split and no-uplift baseline are not stored in `outputs/backtest.csv` (model vs no-uplift delta: N/A in current export).
- **C3 Relative Error (`e = (forecast_units - actual_units) / actual_units`):** `mu` = `0.0627`, `s` = `0.4416`; inside `mu +- 1s` = `83.6%` (vs 68% normal), inside `mu +- 2s` = `97.5%` (vs 95% normal). Verdict: Slightly positive skew with heavier core coverage; empirical bands are safer than strict Gaussian bands.

## Model Card (E2)
- **Intended Use:** 4-week SKU-level weekly demand planning and cold-start replenishment estimation (INR only; `outputs/forecast_cold_start.csv` has 132 rows across 33 SKUs vs brief note 12 rows).
- **Data & Granularity:** Cleaned daily sales (`sale_date`, `sku_id`, `units`, `price`, `is_unit_outlier`, `is_price_anomaly`) rolled up to `weekly_demand.csv` (6,292 rows, 96 SKUs), joined with `sku_master.csv` and `data/calendar.csv`.
- **Methodology:** Ensemble of R2, R4, and R5 (`forecast_r2`, `forecast_r4`, `forecast_r5`, `forecast_units`, `lower_units`, `upper_units`), evaluated on 360 backtest rows across 30 SKUs.
- **Limitations:**
  1. Synthetic dataset may not capture real-world supply shocks, dark-store stockouts, or sudden promo spikes.
  2. Festival windows have only 2-3 historical occurrences, limiting uplift stability.
  3. `25.65%` MAPE and `s = 0.4416` indicate wide SKU-level dispersion, risking over-padding on sparse SKUs.
- **Drift Risks & Governance:**
  1. APE drift: latest 4-week avg APE > 1.5x backtest avg APE (25.65%) -> re-weight R2/R4/R5 and audit promo flags.
  2. Coverage drift: actuals inside `mu +- 1s` / `mu +- 2s` or p80 band drop > 10 pts below baseline -> recalibrate `lower_units`/`upper_units`.
  3. Cold-start prior drift: post-launch error on the 33-SKU cold-start cohort diverges from category priors -> re-run `sql/03_cold_start.sql` and `cold_start.py`.
