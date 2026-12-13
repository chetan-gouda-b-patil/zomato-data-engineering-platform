SELECT
    f_id,
    item AS food_name,
    INITCAP(veg_or_non_veg) AS veg_or_non_veg

FROM {{ source('raw', 'food') }}

WHERE f_id IS NOT NULL

QUALIFY ROW_NUMBER() OVER (PARTITION BY f_id ORDER BY item, veg_or_non_veg) = 1
