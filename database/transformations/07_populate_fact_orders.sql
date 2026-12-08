-- ==============================================================================
-- Transformation: 07_populate_fact_orders.sql
-- Description: Transforms orders staging into fact_orders with consolidated metrics
-- Target: warehouse.fact_orders
-- Grain: One row per distinct order_id
-- Anti-Double-Counting: Pre-aggregates item totals in a CTE before joining
-- Idempotent: ON CONFLICT (order_id) DO UPDATE
-- ==============================================================================

WITH item_aggregates AS (
    SELECT 
        order_id,
        COUNT(order_item_id) AS order_item_count,
        COALESCE(SUM(price), 0.00) AS total_order_value,
        COALESCE(SUM(freight_value), 0.00) AS total_freight_value
    FROM staging.stg_order_items
    GROUP BY order_id
)
INSERT INTO warehouse.fact_orders (
    order_id,
    customer_key,
    purchase_date_key,
    approved_date_key,
    delivered_carrier_date_key,
    delivered_customer_date_key,
    estimated_delivery_date_key,
    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    order_item_count,
    total_order_value,
    total_freight_value,
    delivery_duration_days,
    estimated_difference_days,
    is_delivered_on_time,
    created_at,
    updated_at
)
SELECT 
    so.order_id,
    dc.customer_key,
    TO_CHAR(so.order_purchase_timestamp, 'YYYYMMDD')::INT AS purchase_date_key,
    CASE WHEN so.order_approved_at IS NOT NULL 
         THEN TO_CHAR(so.order_approved_at, 'YYYYMMDD')::INT 
         ELSE NULL END AS approved_date_key,
    CASE WHEN so.order_delivered_carrier_date IS NOT NULL 
         THEN TO_CHAR(so.order_delivered_carrier_date, 'YYYYMMDD')::INT 
         ELSE NULL END AS delivered_carrier_date_key,
    CASE WHEN so.order_delivered_customer_date IS NOT NULL 
         THEN TO_CHAR(so.order_delivered_customer_date, 'YYYYMMDD')::INT 
         ELSE NULL END AS delivered_customer_date_key,
    TO_CHAR(so.order_estimated_delivery_date, 'YYYYMMDD')::INT AS estimated_delivery_date_key,
    LOWER(TRIM(so.order_status)) AS order_status,
    so.order_purchase_timestamp,
    so.order_approved_at,
    so.order_delivered_carrier_date,
    so.order_delivered_customer_date,
    so.order_estimated_delivery_date,
    COALESCE(ia.order_item_count, 0) AS order_item_count,
    COALESCE(ia.total_order_value, 0.00) AS total_order_value,
    COALESCE(ia.total_freight_value, 0.00) AS total_freight_value,
    -- Delivery duration in fractional days
    CASE WHEN so.order_delivered_customer_date IS NOT NULL AND so.order_purchase_timestamp IS NOT NULL
         THEN ROUND(EXTRACT(EPOCH FROM (so.order_delivered_customer_date - so.order_purchase_timestamp)) / 86400.0, 2)
         ELSE NULL END AS delivery_duration_days,
    -- Difference from estimate (positive = days delivered ahead of schedule)
    CASE WHEN so.order_estimated_delivery_date IS NOT NULL AND so.order_delivered_customer_date IS NOT NULL
         THEN ROUND(EXTRACT(EPOCH FROM (so.order_estimated_delivery_date - so.order_delivered_customer_date)) / 86400.0, 2)
         ELSE NULL END AS estimated_difference_days,
    -- On-time compliance flag
    CASE WHEN so.order_delivered_customer_date IS NOT NULL AND so.order_estimated_delivery_date IS NOT NULL
         THEN so.order_delivered_customer_date <= so.order_estimated_delivery_date
         ELSE NULL END AS is_delivered_on_time,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM staging.stg_orders so
JOIN warehouse.dim_customer dc ON so.customer_id = dc.customer_id AND dc.is_current = TRUE
LEFT JOIN item_aggregates ia ON so.order_id = ia.order_id
ON CONFLICT (order_id) DO UPDATE SET
    order_status = EXCLUDED.order_status,
    order_approved_at = EXCLUDED.order_approved_at,
    order_delivered_carrier_date = EXCLUDED.order_delivered_carrier_date,
    order_delivered_customer_date = EXCLUDED.order_delivered_customer_date,
    delivered_customer_date_key = EXCLUDED.delivered_customer_date_key,
    order_item_count = EXCLUDED.order_item_count,
    total_order_value = EXCLUDED.total_order_value,
    total_freight_value = EXCLUDED.total_freight_value,
    delivery_duration_days = EXCLUDED.delivery_duration_days,
    estimated_difference_days = EXCLUDED.estimated_difference_days,
    is_delivered_on_time = EXCLUDED.is_delivered_on_time,
    updated_at = CURRENT_TIMESTAMP;
