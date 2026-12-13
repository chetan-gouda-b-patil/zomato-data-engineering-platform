SELECT
    order_date,
    city,

    COUNT(*) AS orders,

    COALESCE(
        COUNT_IF(is_delivered),
        0
    ) AS delivered_orders,

    ROUND(
        DIV0(
            COALESCE(
                COUNT_IF(order_status = 'Cancelled'),
                0
            ),
            COUNT(*)
        ),
        4
    ) AS cancel_rate,

    SUM(
        IFF(is_delivered, sales_amount, 0)
    ) AS gmv,

    ROUND(
        DIV0(
            SUM(
                IFF(is_delivered, sales_amount, 0)
            ),
            COALESCE(
                COUNT_IF(is_delivered),
                0
            )
        ),
        2
    ) AS aov

FROM {{ ref('fct_orders') }}

GROUP BY 1, 2