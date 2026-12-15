
-- ============================================
-- E-Commerce Data Warehouse
-- Dimensional Model: Star Schema
-- ============================================

CREATE SCHEMA IF NOT EXISTS warehouse;


-- ============================================
-- 1. Customer Dimension
-- ============================================

CREATE TABLE IF NOT EXISTS warehouse.dim_customers (
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL UNIQUE,
    customer_unique_id VARCHAR(32) NOT NULL,
    zip_code_prefix VARCHAR(5),
    city TEXT,
    state VARCHAR(2)
);


-- ============================================
-- 2. Product Dimension
-- ============================================

CREATE TABLE IF NOT EXISTS warehouse.dim_products (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id VARCHAR(32) NOT NULL UNIQUE,
    category_name TEXT,
    category_name_english TEXT,
    product_name_length INTEGER,
    product_description_length INTEGER,
    product_photos_qty INTEGER,
    product_weight_g DOUBLE PRECISION,
    product_length_cm DOUBLE PRECISION,
    product_height_cm DOUBLE PRECISION,
    product_width_cm DOUBLE PRECISION
);


-- ============================================
-- 3. Seller Dimension
-- ============================================

CREATE TABLE IF NOT EXISTS warehouse.dim_sellers (
    seller_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    seller_id VARCHAR(32) NOT NULL UNIQUE,
    zip_code_prefix VARCHAR(5),
    city TEXT,
    state VARCHAR(2)
);


-- ============================================
-- 4. Date Dimension
-- ============================================

CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT NOT NULL,
    day INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name TEXT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);


-- ============================================
-- 5. Sales Fact Table
-- ============================================

CREATE TABLE IF NOT EXISTS warehouse.fact_sales (
    sales_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    order_id VARCHAR(32) NOT NULL,
    order_item_id INTEGER NOT NULL,

    customer_key BIGINT NOT NULL,
    product_key BIGINT NOT NULL,
    seller_key BIGINT NOT NULL,
    date_key INTEGER NOT NULL,

    order_status TEXT NOT NULL,

    price NUMERIC(12, 2) NOT NULL,
    freight_value NUMERIC(12, 2) NOT NULL,

    total_value NUMERIC(12, 2)
        GENERATED ALWAYS AS (price + freight_value) STORED,

    CONSTRAINT uq_order_item
        UNIQUE (order_id, order_item_id),

    CONSTRAINT fk_customer
        FOREIGN KEY (customer_key)
        REFERENCES warehouse.dim_customers(customer_key),

    CONSTRAINT fk_product
        FOREIGN KEY (product_key)
        REFERENCES warehouse.dim_products(product_key),

    CONSTRAINT fk_seller
        FOREIGN KEY (seller_key)
        REFERENCES warehouse.dim_sellers(seller_key),

    CONSTRAINT fk_date
        FOREIGN KEY (date_key)
        REFERENCES warehouse.dim_date(date_key),

    CONSTRAINT chk_price CHECK (price >= 0),
    CONSTRAINT chk_freight CHECK (freight_value >= 0)
);


-- ============================================
-- 6. Indexes for analytical queries
-- ============================================

CREATE INDEX IF NOT EXISTS idx_sales_customer
    ON warehouse.fact_sales(customer_key);

CREATE INDEX IF NOT EXISTS idx_sales_product
    ON warehouse.fact_sales(product_key);

CREATE INDEX IF NOT EXISTS idx_sales_seller
    ON warehouse.fact_sales(seller_key);

CREATE INDEX IF NOT EXISTS idx_sales_date
    ON warehouse.fact_sales(date_key);

CREATE INDEX IF NOT EXISTS idx_sales_order
    ON warehouse.fact_sales(order_id);
