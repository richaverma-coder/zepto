WITH sku_cal AS (
    SELECT
        UPPER(TRIM(m.sku_id)) AS sku_id,
        c.week_no,
        MIN(c.date) AS week_start,
        MAX(c.is_festive_week) AS is_festive_week,
        COALESCE(MAX(NULLIF(TRIM(c.festival_label), '')), '') AS festival_label
    FROM sku_master m
    CROSS JOIN (
        SELECT DISTINCT date, week_no, is_festive_week, festival_label
        FROM calendar
        WHERE week_no BETWEEN 1 AND 144
    ) c
    GROUP BY UPPER(TRIM(m.sku_id)), c.week_no
),
daily_mapped AS (
    SELECT
        UPPER(TRIM(d.sku_id)) AS sku_id,
        c.week_no,
        CAST(d.units AS REAL) AS units
    FROM clean_daily_sales d
    JOIN (
        SELECT DISTINCT date, week_no
        FROM calendar
    ) c
      ON d.sale_date = c.date
)
SELECT
    sc.sku_id,
    sc.week_no,
    PRINTF('%s-W%02d', SUBSTR(sc.week_start, 1, 4), sc.week_no) AS week,
    ROUND(COALESCE(SUM(dm.units), 0.0), 2) AS weekly_units,
    COUNT(dm.units) AS active_days,
    sc.is_festive_week,
    sc.festival_label
FROM sku_cal sc
LEFT JOIN daily_mapped dm
  ON sc.sku_id = dm.sku_id
 AND sc.week_no = dm.week_no
GROUP BY sc.sku_id, sc.week_no, sc.week_start, sc.is_festive_week, sc.festival_label
ORDER BY sc.sku_id, sc.week_no;
