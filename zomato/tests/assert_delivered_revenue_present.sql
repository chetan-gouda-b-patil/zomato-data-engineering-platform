SELECT order_id FROM {{ ref('fct_orders') }}
WHERE is_delivered AND sales_amount IS NULL
