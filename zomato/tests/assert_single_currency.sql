SELECT COUNT(DISTINCT UPPER(TRIM(currency))) AS currency_count,
       COALESCE(COUNT_IF(currency IS NULL OR TRIM(currency) = ''), 0) AS invalid_currency_count
FROM {{ ref('stg_orders') }}
HAVING currency_count <> 1 OR invalid_currency_count > 0
