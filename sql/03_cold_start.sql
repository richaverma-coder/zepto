WITH sku_history AS (
    SELECT
        sku_id,
        COUNT(*) AS observed_weeks,
        AVG(weekly_units) AS avg_weekly_units
    FROM weekly_demand
    GROUP BY sku_id
),
master_joined AS (
    SELECT
        m.sku_id,
        COALESCE(m.category, 'GENERAL') AS category,
        COALESCE(h.observed_weeks, 0) AS observed_weeks,
        h.avg_weekly_units
    FROM sku_master m
    LEFT JOIN sku_history h
        ON m.sku_id = h.sku_id
),
category_prior AS (
    SELECT
        category,
        AVG(avg_weekly_units) AS cat_avg_weekly_units
    FROM master_joined
    WHERE avg_weekly_units IS NOT NULL
    GROUP BY category
)
SELECT
    mj.sku_id,
    mj.category,
    mj.observed_weeks,
    ROUND(COALESCE(mj.avg_weekly_units, cp.cat_avg_weekly_units, 0.0), 2) AS cold_start_weekly_forecast,
    CASE
        WHEN mj.observed_weeks = 0 THEN 'cold_start_category_prior'
        WHEN mj.observed_weeks < 4 THEN 'sparse_history_blend'
        ELSE 'warm_history'
    END AS cohort_status
FROM master_joined mj
LEFT JOIN category_prior cp
    ON mj.category = cp.category
ORDER BY cohort_status, mj.sku_id;