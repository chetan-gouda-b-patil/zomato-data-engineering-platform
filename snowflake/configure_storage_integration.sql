-- Configure secure storage integration between Snowflake and Amazon S3.

USE ROLE ACCOUNTADMIN;

CREATE STORAGE INTEGRATION IF NOT EXISTS ZOMATO_S3_INT
    TYPE = EXTERNAL_STAGE
    STORAGE_PROVIDER = 'S3'
    ENABLED = TRUE
    STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::YOUR_AWS_ACCOUNT_ID:role/YOUR_SNOWFLAKE_ROLE'
    STORAGE_ALLOWED_LOCATIONS = (
        's3://YOUR_S3_BUCKET/raw/'
    );

-- Grant storage integration access to the dbt role.

GRANT USAGE ON INTEGRATION ZOMATO_S3_INT TO ROLE DBT_ROLE;

-- Retrieve Snowflake IAM identity and external ID.

DESC INTEGRATION ZOMATO_S3_INT;