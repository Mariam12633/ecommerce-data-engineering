
-- ============================================
-- Populate E-Commerce Data Warehouse
-- ============================================

-- Reset tables for a full refresh

TRUNCATE TABLE
    warehouse.fact_sales,
    warehouse.dim_customers,
    warehouse.dim_products,
    warehouse.dim_sellers,
    warehouse.dim_date
RESTART IDENTITY;


-- ============================================
-- 1. Populate Customer Dimension
-- ============================================

INSERT INTO warehouse.dim_customers (
    customer_id,
    customer_unique_id,
    zip_code_prefix,
    city,
    state
)
SELECT
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    customer_city,
    customer_state
FROM staging.customers;


-- ============================================
-- 2. Populate Product Dimension
-- ============================================

INSERT INTO warehouse.dim_products (
    product_id,
    category_name,
    category_name_english,
    product_name_length,
    product_description_length,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm
)
SELECT
    p.product_id,
    p.product_category_name,
    COALESCE(
        c.product_category_name_english,
        'unknown'
    ),
    p.product_name_length,
    p.product_description_length,
    p.product_photos_qty,
    p.product_weight_g,
    p.product_length_cm,
    p.product_height_cm,
    p.product_width_cm
FROM staging.products AS p
LEFT JOIN staging.category_translation AS c
    ON p.product_category_name =
       c.product_category_name;


-- ============================================
-- 3. Populate Seller Dimension
-- ============================================

INSERT INTO warehouse.dim_sellers (
    seller_id,
    zip_code_prefix,
    city,
    state
)
SELECT
    seller_id,
    seller_zip_code_prefix,
    seller_city,
    seller_state
FROM staging.sellers;


-- ============================================
-- 4. Populate Date Dimension
-- ============================================

INSERT INTO warehouse.dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month,
    month_name,
    day,
    day_of_week,
    day_name,
    is_weekend
)
SELECT
    TO_CHAR(d, 'YYYYMMDD')::INTEGER,
    d::DATE,
    EXTRACT(YEAR FROM d)::INTEGER,
    EXTRACT(QUARTER FROM d)::INTEGER,
    EXTRACT(MONTH FROM d)::INTEGER,
    TO_CHAR(d, 'FMMonth'),
    EXTRACT(DAY FROM d)::INTEGER,
    EXTRACT(ISODOW FROM d)::INTEGER,
    TO_CHAR(d, 'FMDay'),
    EXTRACT(ISODOW FROM d) IN (6, 7)

FROM GENERATE_SERIES(
    (
        SELECT MIN(order_purchase_timestamp)::DATE
        FROM staging.orders
    ),
    (
        SELECT MAX(order_purchase_timestamp)::DATE
        FROM staging.orders
    ),
    INTERVAL '1 day'
) AS dates(d);


-- ============================================
-- 5. Populate Sales Fact Table
-- ============================================

INSERT INTO warehouse.fact_sales (
    order_id,
    order_item_id,
    customer_key,
    product_key,
    seller_key,
    date_key,
    order_status,
    price,
    freight_value
)
SELECT
    oi.order_id,
    oi.order_item_id,
    dc.customer_key,
    dp.product_key,
    ds.seller_key,
    dd.date_key,
    o.order_status,
    oi.price,
    oi.freight_value

FROM staging.order_items AS oi

INNER JOIN staging.orders AS o
    ON oi.order_id = o.order_id

INNER JOIN warehouse.dim_customers AS dc
    ON o.customer_id = dc.customer_id

INNER JOIN warehouse.dim_products AS dp
    ON oi.product_id = dp.product_id

INNER JOIN warehouse.dim_sellers AS ds
    ON oi.seller_id = ds.seller_id

INNER JOIN warehouse.dim_date AS dd
    ON o.order_purchase_timestamp::DATE = dd.full_date;
