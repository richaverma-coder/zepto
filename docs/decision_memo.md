# Decision Memo: SKU-Level Demand Forecasting Rollout

**Recommendation:** Deploy the R2/R4/R5 ensemble with empirical `+-175.11` unit (80% p80) buffer bands for warm SKUs, and route new or sub-4-week SKUs through the category-prior cold-start fallback (`outputs/forecast_cold_start.csv`).

**Evidence:** Across 360 backtest observations (origins 94, 113, and 134), the pipeline achieved **25.65% MAPE**, with **48.89%** of forecasts inside `+-15%` and **66.67%** inside `+-25%`. Relying on point estimates alone under-buffers roughly one-third of demand spikes.

**Operational Impact:**
- **Replenishment:** Use `forecast_units` as baseline order quantity and `upper_units` as cap guardrails for fast-moving SKUs to curb stockouts without over-ordering slow movers.
- **Cold-Start Governance:** Require manual merchandising review for the first 2 weeks of any new SKU before switching from category priors to rolling averages.
- **Next Iteration:** Segment error bands by SKU velocity tier and add promotional/holiday calendar flags before full dark-store rollout.