SELECT
    sku_id,
    ROUND(AVG(forecast_units), 2) AS avg_weekly_forecast,
    ROUND(SUM(forecast_units), 2) AS total_4w_forecast,
    RANK() OVER (ORDER BY SUM(forecast_units) DESC) AS demand_rank
FROM forecast_next4w
GROUP BY sku_id
ORDER BY demand_rank, sku_id
LIMIT 15;