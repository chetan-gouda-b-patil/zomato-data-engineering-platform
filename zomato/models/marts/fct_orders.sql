{{ config(
    materialized='incremental',
    unique_key='order_id',
    incremental_strategy='merge',
    on_schema_change='append_new_columns'
) }}

SELECT
    order_id,
    order_timestamp,
    order_date,
    customer_id,
    restaurant_id,
    city,
    cuisine,
    UPPER(TRIM(currency)) AS currency,
    payment_method,
    order_status,
    is_delivered,
    items_count,
    sales_qty,
    subtotal,
    discount,
    delivery_fee,
    gst,
    sales_amount,
    customer_rating,
    delivery_time_min,
    _loaded_at

FROM {{ ref('stg_orders') }}

{% if is_incremental() %}

    WHERE _loaded_at >= (

        SELECT DATEADD(day, -1, COALESCE(
            MAX(_loaded_at),
            '1900-01-01'::TIMESTAMP_NTZ
        ))

        FROM {{ this }}

    )

{% endif %}
