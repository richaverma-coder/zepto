SELECT
    sku_id,
    strftime('%Y-W%W', sale_date) AS week,
    SUM(units) AS weekly_units,
    COUNT(*) AS active_days
FROM clean_daily_sales
GROUP BY sku_id, strftime('%Y-W%W', sale_date)
ORDER BY sku_id, week;