-- ==============================================================================
-- Reconciliation & Count Validation Queries
-- Description: Verifies zero data loss by comparing source staging record counts
--              against target warehouse dimensions and fact tables.
-- ==============================================================================

-- 1. Customers Reconciliation
SELECT 
    'Customers' AS entity,
    (SELECT COUNT(DISTINCT customer_id) FROM staging.stg_customers) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.dim_customer WHERE is_current = TRUE) AS warehouse_count,
    (SELECT COUNT(DISTINCT customer_id) FROM staging.stg_customers) - 
    (SELECT COUNT(*) FROM warehouse.dim_customer WHERE is_current = TRUE) AS discrepancy;

-- 2. Sellers Reconciliation
SELECT 
    'Sellers' AS entity,
    (SELECT COUNT(DISTINCT seller_id) FROM staging.stg_sellers) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.dim_seller WHERE is_current = TRUE) AS warehouse_count,
    (SELECT COUNT(DISTINCT seller_id) FROM staging.stg_sellers) - 
    (SELECT COUNT(*) FROM warehouse.dim_seller WHERE is_current = TRUE) AS discrepancy;

-- 3. Products Reconciliation
SELECT 
    'Products' AS entity,
    (SELECT COUNT(DISTINCT product_id) FROM staging.stg_products) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.dim_product WHERE is_current = TRUE) AS warehouse_count,
    (SELECT COUNT(DISTINCT product_id) FROM staging.stg_products) - 
    (SELECT COUNT(*) FROM warehouse.dim_product WHERE is_current = TRUE) AS discrepancy;

-- 4. Orders Reconciliation
SELECT 
    'Orders' AS entity,
    (SELECT COUNT(DISTINCT order_id) FROM staging.stg_orders) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.fact_orders) AS warehouse_count,
    (SELECT COUNT(DISTINCT order_id) FROM staging.stg_orders) - 
    (SELECT COUNT(*) FROM warehouse.fact_orders) AS discrepancy;

-- 5. Order Items Reconciliation
SELECT 
    'Order Items' AS entity,
    (SELECT COUNT(*) FROM staging.stg_order_items) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.fact_order_items) AS warehouse_count,
    (SELECT COUNT(*) FROM staging.stg_order_items) - 
    (SELECT COUNT(*) FROM warehouse.fact_order_items) AS discrepancy;

-- 6. Payments Reconciliation
SELECT 
    'Payments' AS entity,
    (SELECT COUNT(*) FROM staging.stg_payments) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.fact_payments) AS warehouse_count,
    (SELECT COUNT(*) FROM staging.stg_payments) - 
    (SELECT COUNT(*) FROM warehouse.fact_payments) AS discrepancy;

-- 7. Reviews Reconciliation
SELECT 
    'Reviews' AS entity,
    (SELECT COUNT(*) FROM staging.stg_reviews) AS staging_count,
    (SELECT COUNT(*) FROM warehouse.fact_reviews) AS warehouse_count,
    (SELECT COUNT(*) FROM staging.stg_reviews) - 
    (SELECT COUNT(*) FROM warehouse.fact_reviews) AS discrepancy;

-- 8. Order Financials Reconciliation (Verifies Item Price Sum matches Order Total Value)
WITH order_item_sums AS (
    SELECT order_id, SUM(price) AS sum_price, SUM(freight_value) AS sum_freight
    FROM warehouse.fact_order_items
    GROUP BY order_id
)
SELECT 
    'Order Financial Integrity Check' AS check_name,
    COUNT(*) AS checked_orders,
    COUNT(CASE WHEN ABS(fo.total_order_value - ois.sum_price) > 0.01 THEN 1 END) AS mismatched_order_values,
    COUNT(CASE WHEN ABS(fo.total_freight_value - ois.sum_freight) > 0.01 THEN 1 END) AS mismatched_freight_values
FROM warehouse.fact_orders fo
JOIN order_item_sums ois ON fo.order_id = ois.order_id;
