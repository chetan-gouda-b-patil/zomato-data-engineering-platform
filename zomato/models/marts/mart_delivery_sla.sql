SELECT
    city,

    HOUR(order_timestamp) AS order_hour,

    COUNT(*) AS delivered_orders,

    ROUND(
        MEDIAN(delivery_time_min), 1
    ) AS p50_delivery_min,

    ROUND(
        PERCENTILE_CONT(0.9)
        WITHIN GROUP (ORDER BY delivery_time_min),
        1
    ) AS p90_delivery_min,

    ROUND(
        DIV0(
            COUNT_IF(
                delivery_time_min > {{ var('late_delivery_minutes') }}
            ),
            COUNT(*)
        ), 4
    ) AS late_rate

FROM {{ ref('fct_orders') }}

WHERE is_delivered

GROUP BY 1, 2