{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='merge',
    on_schema_change='append_new_columns',
    alias='fact_order_items'
) }}

SELECT
    oi.order_item_id,
    oi.order_id,
    oi.restaurant_id,
    oi.f_id,

    o.order_timestamp AS order_ts,
    o.order_date,
    o.city,
    UPPER(TRIM(o.currency)) AS currency,

    oi.price,
    oi.quantity,
    oi.line_amount,

    GREATEST(
        oi._loaded_at,
        o._loaded_at
    ) AS _loaded_at

FROM {{ ref('stg_order_items') }} oi

INNER JOIN {{ ref('stg_orders') }} o
    USING (order_id)

{% if is_incremental() %}

    WHERE GREATEST(
        oi._loaded_at,
        o._loaded_at
    ) >= (

        SELECT DATEADD(day, -1, COALESCE(
            MAX(_loaded_at),
            '1900-01-01'::TIMESTAMP_NTZ
        ))

        FROM {{ this }}

    )

{% endif %}
