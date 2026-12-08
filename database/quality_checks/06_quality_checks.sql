-- ==============================================================================
-- Quality Checks: 06_quality_checks.sql
-- Description: Automated SQL assertions for Data Warehouse Integrity & Testing
-- ==============================================================================

-- 1. Check for Duplicate Grain in Fact Tables
-- Assertion: fact_orders must have strictly one row per order_id
SELECT 
    'fact_orders_uniqueness' AS check_name,
    order_id,
    COUNT(*) AS record_count
FROM warehouse.fact_orders
GROUP BY order_id
HAVING COUNT(*) > 1;

-- Assertion: fact_order_items must have strictly one row per (order_id, order_item_id)
SELECT 
    'fact_order_items_uniqueness' AS check_name,
    order_id,
    order_item_id,
    COUNT(*) AS record_count
FROM warehouse.fact_order_items
GROUP BY order_id, order_item_id
HAVING COUNT(*) > 1;

-- 2. Referential Integrity Assertions
-- Assertion: All fact_order_items must map to a valid fact_orders record
SELECT 
    'orphaned_order_items' AS check_name,
    foi.order_item_fact_key,
    foi.order_id
FROM warehouse.fact_order_items foi
LEFT JOIN warehouse.fact_orders fo ON foi.order_fact_key = fo.order_fact_key
WHERE fo.order_fact_key IS NULL;

-- Assertion: All fact_orders must map to a valid dim_customer record
SELECT 
    'orders_missing_customer' AS check_name,
    fo.order_id,
    fo.customer_key
FROM warehouse.fact_orders fo
LEFT JOIN warehouse.dim_customer dc ON fo.customer_key = dc.customer_key
WHERE dc.customer_key IS NULL;

-- 3. Business Range and Threshold Assertions
-- Assertion: Price and Freight must never be negative
SELECT 
    'negative_pricing_check' AS check_name,
    order_item_fact_key,
    order_id,
    price,
    freight_value
FROM warehouse.fact_order_items
WHERE price < 0 OR freight_value < 0;

-- Assertion: Review scores must be between 1 and 5
SELECT 
    'invalid_review_score' AS check_name,
    review_fact_key,
    review_id,
    review_score
FROM warehouse.fact_reviews
WHERE review_score NOT BETWEEN 1 AND 5;

-- Assertion: Delivery customer date must be on or after purchase date
SELECT 
    'anachronistic_delivery_check' AS check_name,
    order_id,
    order_purchase_timestamp,
    order_delivered_customer_date
FROM warehouse.fact_orders
WHERE order_delivered_customer_date < order_purchase_timestamp;
