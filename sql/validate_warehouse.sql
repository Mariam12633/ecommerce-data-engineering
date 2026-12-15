
-- ============================================
-- Data Warehouse Validation
-- ============================================


-- 1. Dimension and fact row counts

SELECT 'dim_customers' AS table_name, COUNT(*) AS row_count
FROM warehouse.dim_customers

UNION ALL

SELECT 'dim_products', COUNT(*)
FROM warehouse.dim_products

UNION ALL

SELECT 'dim_sellers', COUNT(*)
FROM warehouse.dim_sellers

UNION ALL

SELECT 'dim_date', COUNT(*)
FROM warehouse.dim_date

UNION ALL

SELECT 'fact_sales', COUNT(*)
FROM warehouse.fact_sales

ORDER BY table_name;


-- 2. Compare source and warehouse row counts

SELECT
    source.row_count AS staging_count,
    target.row_count AS warehouse_count,

    CASE
        WHEN source.row_count = target.row_count
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM (
    SELECT COUNT(*) AS row_count
    FROM staging.order_items
) AS source

CROSS JOIN (
    SELECT COUNT(*) AS row_count
    FROM warehouse.fact_sales
) AS target;


-- 3. Validate monetary amounts

WITH source AS (
    SELECT
        SUM(price::NUMERIC(12, 2)) AS total_price,
        SUM(freight_value::NUMERIC(12, 2)) AS total_freight
    FROM staging.order_items
),

target AS (
    SELECT
        SUM(price) AS total_price,
        SUM(freight_value) AS total_freight
    FROM warehouse.fact_sales
)

SELECT
    source.total_price AS staging_price,
    target.total_price AS warehouse_price,

    source.total_freight AS staging_freight,
    target.total_freight AS warehouse_freight,

    CASE
        WHEN source.total_price = target.total_price
        AND source.total_freight = target.total_freight
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM source
CROSS JOIN target;


-- 4. Validate calculated amounts

SELECT
    COUNT(*) AS invalid_total_values,

    CASE
        WHEN COUNT(*) = 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM warehouse.fact_sales

WHERE total_value <> price + freight_value;


-- 5. Validate duplicate business keys

SELECT
    COUNT(*) AS duplicate_keys,

    CASE
        WHEN COUNT(*) = 0 THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM (
    SELECT
        order_id,
        order_item_id

    FROM warehouse.fact_sales

    GROUP BY order_id, order_item_id

    HAVING COUNT(*) > 1
) AS duplicates;


-- 6. Validate date range

SELECT
    MIN(full_date) AS first_date,
    MAX(full_date) AS last_date,
    COUNT(*) AS calendar_days
FROM warehouse.dim_date;
