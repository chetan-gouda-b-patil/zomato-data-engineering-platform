-- Fails (returns a row) if Gold revenue
-- does not match the order fact.

WITH fact AS (

    SELECT
        SUM(
            IFF(is_delivered, sales_amount, 0)
        ) AS total

    FROM {{ ref('fct_orders') }}

),

mart AS (

    SELECT
        SUM(gmv) AS total

    FROM {{ ref('mart_daily_city_revenue') }}

)

SELECT
    fact.total AS fact_total,
    mart.total AS mart_total

FROM fact

CROSS JOIN mart

WHERE ABS(
    COALESCE(fact.total, 0)
    - COALESCE(mart.total, 0)
) > 0.01