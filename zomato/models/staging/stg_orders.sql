-- Retain the latest version of each order.
-- Late order status changes are picked up.

SELECT
    order_id,
    order_timestamp,
    order_date,

    user_id AS customer_id,
    r_id AS restaurant_id,

    TRIM(
        COALESCE(
            REGEXP_SUBSTR(restaurant_city, '[^,]+$'),
            restaurant_city
        )
    ) AS city,

    cuisine,
    items_count,
    sales_qty,
    subtotal,
    discount,
    delivery_fee,
    gst,
    sales_amount,
    currency,
    payment_method,
    order_status,

    (order_status = 'Delivered') AS is_delivered,

    customer_rating,
    delivery_time_min,
    _loaded_at

FROM {{ source('raw', 'orders') }}

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_id
    ORDER BY _loaded_at DESC
) = 1