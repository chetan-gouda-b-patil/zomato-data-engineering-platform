-- Load RAW tables from AWS S3.
-- Airflow executes this file.

USE ROLE DBT_ROLE;
USE WAREHOUSE ZOMATO_WH;

-- 1. Restaurants

COPY INTO ZOMATO.RAW.restaurants
FROM (
    SELECT
        $1, $2, $3, $4,
        $5, $6, $7, $8,
        METADATA$START_SCAN_TIME
    FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/restaurants/
)
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 2. Users

COPY INTO ZOMATO.RAW.users
FROM (
    SELECT
        $1, $2, $3, $4, $5,
        $6, $7, $8, $9, $10,
        METADATA$START_SCAN_TIME
    FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/users/
)
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 3. Food

COPY INTO ZOMATO.RAW.food
FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/food/
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 4. Menu

COPY INTO ZOMATO.RAW.menu
FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/menu/
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 5. Orders

COPY INTO ZOMATO.RAW.orders
FROM (
    SELECT
        $1, $2, $3, $4, $5,
        $6, $7, $8, $9, $10,
        $11, $12, $13, $14, $15,
        $16, $17, $18, $19,
        METADATA$START_SCAN_TIME
    FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/orders/
)
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 6. Order Items

COPY INTO ZOMATO.RAW.order_items
FROM (
    SELECT
        $1, $2, $3, $4,
        $5, $6, $7,
        METADATA$START_SCAN_TIME
    FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/order_items/
)
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- 7. Reviews

COPY INTO ZOMATO.RAW.reviews
FROM (
    SELECT
        $1, $2, $3, $4,
        $5, $6, $7,
        METADATA$START_SCAN_TIME
    FROM @ZOMATO.RAW.ZOMATO_RAW_STAGE/reviews/
)
ON_ERROR = 'ABORT_STATEMENT'
FORCE = FALSE;


-- Validate RAW table counts

SELECT 'restaurants' AS table_name,
       COUNT(*) AS row_count
FROM ZOMATO.RAW.restaurants

UNION ALL

SELECT 'users', COUNT(*)
FROM ZOMATO.RAW.users

UNION ALL

SELECT 'food', COUNT(*)
FROM ZOMATO.RAW.food

UNION ALL

SELECT 'menu', COUNT(*)
FROM ZOMATO.RAW.menu

UNION ALL

SELECT 'orders', COUNT(*)
FROM ZOMATO.RAW.orders

UNION ALL

SELECT 'order_items', COUNT(*)
FROM ZOMATO.RAW.order_items

UNION ALL

SELECT 'reviews', COUNT(*)
FROM ZOMATO.RAW.reviews

ORDER BY table_name;