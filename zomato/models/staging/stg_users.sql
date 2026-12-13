-- Clean customer data, hash emails
-- and retain the latest customer record.

SELECT
    user_id::NUMBER AS customer_id,
    name AS customer_name,

    SHA2(LOWER(email)) AS email_hash,

    TRY_TO_NUMBER(age) AS age,

    gender,
    marital_status,
    occupation,

    monthly_income AS income_band,

    education,

    TRY_TO_NUMBER(family_size) AS family_size

FROM {{ source('raw', 'users') }}

WHERE TRY_TO_NUMBER(user_id) IS NOT NULL

QUALIFY ROW_NUMBER() OVER (
    PARTITION BY TRY_TO_NUMBER(user_id)
    ORDER BY _loaded_at DESC
) = 1