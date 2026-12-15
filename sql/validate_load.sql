
SELECT 'customers' AS table_name, COUNT(*) AS row_count
FROM staging.customers

UNION ALL

SELECT 'geolocation', COUNT(*)
FROM staging.geolocation

UNION ALL

SELECT 'order_items', COUNT(*)
FROM staging.order_items

UNION ALL

SELECT 'payments', COUNT(*)
FROM staging.payments

UNION ALL

SELECT 'reviews', COUNT(*)
FROM staging.reviews

UNION ALL

SELECT 'orders', COUNT(*)
FROM staging.orders

UNION ALL

SELECT 'products', COUNT(*)
FROM staging.products

UNION ALL

SELECT 'sellers', COUNT(*)
FROM staging.sellers

UNION ALL

SELECT 'category_translation', COUNT(*)
FROM staging.category_translation

ORDER BY table_name;
