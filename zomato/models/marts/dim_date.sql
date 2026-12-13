WITH bounds AS (
    SELECT LEAST(COALESCE(MIN(order_date), '2024-01-01'::DATE), '2024-01-01'::DATE) AS start_date,
           GREATEST(COALESCE(MAX(order_date), CURRENT_DATE()), DATEADD(year, 5, CURRENT_DATE())) AS end_date
    FROM {{ ref('stg_orders') }}
), numbers AS (
    SELECT ROW_NUMBER() OVER (ORDER BY SEQ4()) - 1 AS n
    FROM TABLE(GENERATOR(ROWCOUNT => 100000))
), spine AS (
    SELECT DATEADD(day, n, start_date)::DATE AS date_day
    FROM numbers CROSS JOIN bounds
    WHERE n <= DATEDIFF(day, start_date, end_date)
)
SELECT date_day, YEAR(date_day) AS year, MONTH(date_day) AS month,
       MONTHNAME(date_day) AS month_name, DAYNAME(date_day) AS day_name,
       DAYOFWEEKISO(date_day) >= 6 AS is_weekend,
       QUARTER(date_day) AS quarter, WEEKISO(date_day) AS week_number,
       DAY(date_day) AS day_of_month, DAYOFWEEKISO(date_day) AS day_of_week
FROM spine
