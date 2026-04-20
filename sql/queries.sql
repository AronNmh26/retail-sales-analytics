-- Core KPI query
SELECT
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(CASE WHEN SUM(revenue) = 0 THEN 0 ELSE (SUM(profit) * 100.0 / SUM(revenue)) END, 2) AS profit_margin_pct
FROM sales_cleaned;

-- Revenue by category
SELECT category, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_cleaned
GROUP BY category
ORDER BY total_revenue DESC;

-- Revenue and profit by region
SELECT region, ROUND(SUM(revenue), 2) AS total_revenue, ROUND(SUM(profit), 2) AS total_profit
FROM sales_cleaned
GROUP BY region
ORDER BY total_profit DESC;

-- Top 10 products by revenue
SELECT product, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_cleaned
GROUP BY product
ORDER BY total_revenue DESC
LIMIT 10;

-- Worst-performing products by revenue
SELECT product, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_cleaned
GROUP BY product
ORDER BY total_revenue ASC
LIMIT 10;

-- Monthly trend with moving average (SQLite window function)
WITH monthly AS (
    SELECT
        strftime('%Y-%m', date) AS year_month,
        SUM(revenue) AS monthly_revenue
    FROM sales_cleaned
    GROUP BY year_month
)
SELECT
    year_month,
    ROUND(monthly_revenue, 2) AS monthly_revenue,
    ROUND(
        AVG(monthly_revenue) OVER (
            ORDER BY year_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS moving_avg_3m
FROM monthly
ORDER BY year_month;
