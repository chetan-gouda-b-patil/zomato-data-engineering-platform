-- Clean restaurant data and retain the latest record.

SELECT
    TRY_TO_NUMBER(id) AS restaurant_id,
    name AS restaurant_name,

    TRIM(
        COALESCE(
            REGEXP_SUBSTR(city, '[^,]+$'),
            city
        )
    ) AS city,

    TRY_TO_DECIMAL(
        NULLIF(TRIM(rating), '--'), 3, 1
    ) AS rating,

    TRY_TO_NUMBER(
        REGEXP_SUBSTR(REPLACE(rating_count, ',', ''), '[0-9]+')
    ) AS rating_count,

    TRY_TO_NUMBER(
        REGEXP_SUBSTR(REPLACE(cost, ',', ''), '[0-9]+')
    ) AS cost_for_two,

    cuisine,
    lic_no AS license_no

FROM {{ source('raw', 'restaurants') }}

WHERE TRY_TO_NUMBER(id) IS NOT NULL

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY TRY_TO_NUMBER(id)
    ORDER BY _loaded_at DESC
) = 1
