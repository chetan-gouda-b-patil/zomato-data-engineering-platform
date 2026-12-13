-- Fresh deployment only; existing tables are not replaced.
USE ROLE ACCOUNTADMIN;
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.restaurants (
id STRING, name STRING, city STRING, rating STRING, rating_count STRING,
cost STRING, cuisine STRING, lic_no STRING, _loaded_at TIMESTAMP_NTZ
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.users (
user_id STRING, name STRING, email STRING, age STRING, gender STRING,
marital_status STRING, occupation STRING, monthly_income STRING,
education STRING, family_size STRING, _loaded_at TIMESTAMP_NTZ
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.food (
f_id STRING, item STRING, veg_or_non_veg STRING
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.menu (
menu_id STRING, r_id STRING, f_id STRING, cuisine STRING, price STRING
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.orders (
order_id NUMBER, order_timestamp TIMESTAMP_NTZ, order_date DATE, user_id NUMBER,
r_id NUMBER, restaurant_city STRING, cuisine STRING, items_count NUMBER,
sales_qty NUMBER, subtotal NUMBER(18,2), discount NUMBER(18,2), delivery_fee NUMBER(18,2),
gst NUMBER(18,2), sales_amount NUMBER(18,2), currency STRING, payment_method STRING,
order_status STRING, customer_rating NUMBER(3,1), delivery_time_min NUMBER(10,2),
_loaded_at TIMESTAMP_NTZ
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.order_items (
order_item_id NUMBER, order_id NUMBER, r_id NUMBER, f_id STRING,
price NUMBER(18,2), quantity NUMBER, line_amount NUMBER(18,2), _loaded_at TIMESTAMP_NTZ
);
CREATE TABLE IF NOT EXISTS ZOMATO.RAW.reviews (
review_id NUMBER, order_id NUMBER, user_id NUMBER, restaurant_id NUMBER,
rating NUMBER(3,1), comment STRING, review_date DATE, _loaded_at TIMESTAMP_NTZ
);
