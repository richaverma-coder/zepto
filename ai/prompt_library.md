# Prompt Library (D1 & D3)

## D1 — Data Cleaning & Leakage Audit Prompt
- **Goal:** Audit `clean_data.py` for missing values, negative units, outlier handling, and future-date leakage.
- **Prompt:** "Review a daily SKU sales cleaning script using `sale_date`, `sku_id`, `units`, and `price`. Identify any row-dropping bias, group-median leakage, and verify whether `is_unit_outlier` flags spikes without deleting valid promo/festival demand."
- **Expected Check:** Confirm `sale_date` parsing, non-negative `units`, and SKU-level audit logging before SQL aggregation.

## D3 — Forecast Error & Stockout Risk Prompt
- **Goal:** Explain why 80% error bands (`+-175.11` units) behave differently for fast-moving vs. long-tail SKUs.
- **Prompt:** "Given a 4-week SKU forecast with backtest MAPE 25.65%, within +-15% at 48.89%, and within +-25% at 66.67%, draft an operational rule for reorder buffers and cold-start SKUs."
- **Expected Check:** Tie `lower_units` and `upper_units` to service-level trade-offs and flag SKUs with fewer than 4 observed weeks.