USE ROLE DBT_ROLE;
USE WAREHOUSE ZOMATO_WH;
SELECT table_name, column_name, data_type, numeric_precision, numeric_scale
FROM ZOMATO.INFORMATION_SCHEMA.COLUMNS
WHERE table_schema = 'RAW' AND (
 (table_name = 'ORDERS' AND column_name IN ('SUBTOTAL','DISCOUNT','DELIVERY_FEE','GST','SALES_AMOUNT','CUSTOMER_RATING','DELIVERY_TIME_MIN'))
 OR (table_name = 'ORDER_ITEMS' AND column_name IN ('PRICE','LINE_AMOUNT'))
 OR (table_name = 'REVIEWS' AND column_name = 'RATING'))
ORDER BY table_name, ordinal_position;
