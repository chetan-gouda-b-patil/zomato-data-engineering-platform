SELECT o.order_date, COUNT(*) AS unmatched_orders
FROM {{ ref('fct_orders') }} o
LEFT JOIN {{ ref('dim_date') }} d ON o.order_date = d.date_day
WHERE d.date_day IS NULL
GROUP BY o.order_date
