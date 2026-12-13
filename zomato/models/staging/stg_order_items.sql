SELECT
    order_item_id,
    order_id,

    r_id AS restaurant_id,

    f_id,

    price::DECIMAL(18, 2) AS price,

    quantity::NUMBER AS quantity,

    line_amount::DECIMAL(18, 2) AS line_amount,

    _loaded_at

FROM {{ source('raw', 'order_items') }}

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY order_item_id
    ORDER BY _loaded_at DESC
) = 1
