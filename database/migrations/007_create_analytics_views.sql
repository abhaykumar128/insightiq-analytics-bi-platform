-- ==============================================================================
-- Migration: 007_create_analytics_views.sql
-- Description: Semantic Analytics Views (Safe Aggregations - Anti-Double-Counting)
-- Schema: analytics
-- ==============================================================================

-- 1. v_order_summary: High-level view joining orders to conformed dimensions without Cartesian fan-out
CREATE OR REPLACE VIEW analytics.v_order_summary AS
SELECT 
    fo.order_id,
    fo.order_status,
    fo.order_purchase_timestamp,
    d_purch.full_date AS purchase_date,
    d_purch.year AS purchase_year,
    d_purch.month AS purchase_month,
    d_purch.quarter AS purchase_quarter,
    dc.customer_unique_id,
    dc.customer_city,
    dc.customer_state,
    fo.order_item_count,
    fo.total_order_value,
    fo.total_freight_value,
    (fo.total_order_value + fo.total_freight_value) AS total_gross_value,
    fo.delivery_duration_days,
    fo.estimated_difference_days,
    fo.is_delivered_on_time
FROM warehouse.fact_orders fo
JOIN warehouse.dim_customer dc ON fo.customer_key = dc.customer_key
JOIN warehouse.dim_date d_purch ON fo.purchase_date_key = d_purch.date_key;

COMMENT ON VIEW analytics.v_order_summary IS 'Comprehensive order-level semantic view combining customer demographics and delivery KPIs';

-- 2. v_daily_sales: Daily business performance metrics
CREATE OR REPLACE VIEW analytics.v_daily_sales AS
SELECT 
    d.full_date,
    d.year,
    d.month,
    d.quarter,
    d.day_name,
    d.is_weekend,
    COUNT(DISTINCT fo.order_id) AS total_orders,
    SUM(fo.order_item_count) AS total_items_sold,
    COALESCE(SUM(fo.total_order_value), 0.00) AS total_product_revenue,
    COALESCE(SUM(fo.total_freight_value), 0.00) AS total_freight_revenue,
    COALESCE(SUM(fo.total_order_value + fo.total_freight_value), 0.00) AS total_gross_revenue,
    ROUND(AVG(fo.total_order_value), 2) AS average_order_value
FROM warehouse.dim_date d
LEFT JOIN warehouse.fact_orders fo ON d.date_key = fo.purchase_date_key
GROUP BY d.full_date, d.year, d.month, d.quarter, d.day_name, d.is_weekend;

COMMENT ON VIEW analytics.v_daily_sales IS 'Daily rolled-up sales metrics, revenue KPIs, and order counts';

-- 3. v_product_category_performance: Product category analytics with safe item-level rollups
CREATE OR REPLACE VIEW analytics.v_product_category_performance AS
SELECT 
    COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown / Not Stated') AS category_name,
    COUNT(DISTINCT foi.order_id) AS unique_orders,
    COUNT(foi.order_item_fact_key) AS total_units_sold,
    SUM(foi.price) AS total_category_revenue,
    SUM(foi.freight_value) AS total_freight_charged,
    ROUND(AVG(foi.price), 2) AS average_unit_price,
    ROUND(AVG(foi.freight_value), 2) AS average_freight_per_unit
FROM warehouse.fact_order_items foi
JOIN warehouse.dim_product dp ON foi.product_key = dp.product_key
GROUP BY COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown / Not Stated');

COMMENT ON VIEW analytics.v_product_category_performance IS 'Category-level product sales volume, pricing benchmarks, and freight breakdown';

-- 4. v_customer_rfm: Recency, Frequency, Monetary (RFM) Segmentation base view
CREATE OR REPLACE VIEW analytics.v_customer_rfm AS
SELECT 
    dc.customer_unique_id,
    MIN(fo.order_purchase_timestamp) AS first_order_date,
    MAX(fo.order_purchase_timestamp) AS last_order_date,
    DATE_PART('day', CURRENT_TIMESTAMP - MAX(fo.order_purchase_timestamp)) AS recency_days,
    COUNT(DISTINCT fo.order_id) AS frequency_orders,
    SUM(fo.total_order_value) AS monetary_total_spend,
    ROUND(AVG(fo.total_order_value), 2) AS monetary_avg_spend_per_order
FROM warehouse.dim_customer dc
JOIN warehouse.fact_orders fo ON dc.customer_key = fo.customer_key
GROUP BY dc.customer_unique_id;

COMMENT ON VIEW analytics.v_customer_rfm IS 'Customer-level RFM metrics based on customer_unique_id across their full order history';

-- 5. v_delivery_performance: Operational delivery SLA and transit metrics by destination state
CREATE OR REPLACE VIEW analytics.v_delivery_performance AS
SELECT 
    dc.customer_state,
    COUNT(fo.order_id) AS total_orders,
    COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END) AS on_time_deliveries,
    COUNT(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1 END) AS late_deliveries,
    ROUND(
        (COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(CASE WHEN fo.is_delivered_on_time IS NOT NULL THEN 1 END), 0) * 100), 2
    ) AS on_time_delivery_rate_pct,
    ROUND(AVG(fo.delivery_duration_days), 2) AS avg_delivery_duration_days,
    ROUND(AVG(fo.estimated_difference_days), 2) AS avg_days_ahead_of_estimate
FROM warehouse.fact_orders fo
JOIN warehouse.dim_customer dc ON fo.customer_key = dc.customer_key
WHERE fo.order_status = 'delivered'
GROUP BY dc.customer_state;

COMMENT ON VIEW analytics.v_delivery_performance IS 'Logistics performance summary reporting delivery duration and on-time SLA rates by state';
