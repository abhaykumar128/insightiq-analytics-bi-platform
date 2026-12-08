-- ==============================================================================
-- Reporting Views: 08_reporting_views.sql
-- Description: Business Intelligence semantic reporting views in schema analytics
-- Includes: 
-- 1. vw_daily_sales
-- 2. vw_monthly_sales
-- 3. vw_category_performance
-- 4. vw_customer_summary
-- 5. vw_seller_performance
-- 6. vw_delivery_performance
-- 7. vw_payment_summary
-- 8. vw_review_summary
-- 9. vw_geographic_performance
-- ==============================================================================

-- 1. vw_daily_sales
-- Aggregates orders, item volume, product revenue, and freight by calendar day
CREATE OR REPLACE VIEW analytics.vw_daily_sales AS
SELECT 
    d.full_date,
    d.year,
    d.month,
    d.quarter,
    d.day_name,
    d.is_weekend,
    COUNT(DISTINCT fo.order_id) AS total_orders,
    COALESCE(SUM(fo.order_item_count), 0) AS total_items_sold,
    COALESCE(SUM(fo.total_order_value), 0.00) AS total_product_revenue,
    COALESCE(SUM(fo.total_freight_value), 0.00) AS total_freight_revenue,
    COALESCE(SUM(fo.total_order_value + fo.total_freight_value), 0.00) AS total_gross_merchandise_value,
    ROUND(AVG(fo.total_order_value), 2) AS average_order_value
FROM warehouse.dim_date d
LEFT JOIN warehouse.fact_orders fo ON d.date_key = fo.purchase_date_key
GROUP BY d.full_date, d.year, d.month, d.quarter, d.day_name, d.is_weekend;

COMMENT ON VIEW analytics.vw_daily_sales IS 'Daily rolled-up sales metrics, order counts, product revenue, and freight breakdown';

-- 2. vw_monthly_sales
-- Monthly revenue trends, order volume, and year-over-year rollups
CREATE OR REPLACE VIEW analytics.vw_monthly_sales AS
SELECT 
    d.year,
    d.month,
    d.month_name,
    d.quarter,
    COUNT(DISTINCT fo.order_id) AS total_orders,
    COALESCE(SUM(fo.order_item_count), 0) AS total_items_sold,
    COALESCE(SUM(fo.total_order_value), 0.00) AS total_product_revenue,
    COALESCE(SUM(fo.total_freight_value), 0.00) AS total_freight_revenue,
    COALESCE(SUM(fo.total_order_value + fo.total_freight_value), 0.00) AS total_gross_value,
    ROUND(AVG(fo.total_order_value), 2) AS average_order_value
FROM warehouse.dim_date d
LEFT JOIN warehouse.fact_orders fo ON d.date_key = fo.purchase_date_key
GROUP BY d.year, d.month, d.month_name, d.quarter;

COMMENT ON VIEW analytics.vw_monthly_sales IS 'Monthly historical revenue and order velocity aggregations';

-- 3. vw_category_performance
-- Item-level product category analysis (units sold, product revenue, average freight)
CREATE OR REPLACE VIEW analytics.vw_category_performance AS
SELECT 
    COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown / Not Stated') AS category_name,
    COUNT(DISTINCT foi.order_id) AS unique_orders,
    COUNT(foi.order_item_fact_key) AS total_units_sold,
    SUM(foi.price) AS total_product_revenue,
    SUM(foi.freight_value) AS total_freight_revenue,
    ROUND(AVG(foi.price), 2) AS average_unit_price,
    ROUND(AVG(foi.freight_value), 2) AS average_freight_per_unit
FROM warehouse.fact_order_items foi
JOIN warehouse.dim_product dp ON foi.product_key = dp.product_key
GROUP BY COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown / Not Stated');

COMMENT ON VIEW analytics.vw_category_performance IS 'Category sales volume, pricing benchmarks, and freight breakdown';

-- 4. vw_customer_summary
-- Customer repeat behavior, order frequency, total lifetime spend, and location
CREATE OR REPLACE VIEW analytics.vw_customer_summary AS
SELECT 
    dc.customer_unique_id,
    MAX(dc.customer_city) AS primary_city,
    MAX(dc.customer_state) AS primary_state,
    MIN(fo.order_purchase_timestamp) AS first_purchase_date,
    MAX(fo.order_purchase_timestamp) AS last_purchase_date,
    COUNT(DISTINCT fo.order_id) AS total_lifetime_orders,
    SUM(fo.order_item_count) AS total_lifetime_items,
    SUM(fo.total_order_value) AS total_lifetime_product_spend,
    SUM(fo.total_freight_value) AS total_lifetime_freight_spend,
    ROUND(AVG(fo.total_order_value), 2) AS average_order_value
FROM warehouse.dim_customer dc
JOIN warehouse.fact_orders fo ON dc.customer_key = fo.customer_key
GROUP BY dc.customer_unique_id;

COMMENT ON VIEW analytics.vw_customer_summary IS 'Customer lifetime value, order frequency, and retention summary';

-- 5. vw_seller_performance
-- Merchant sales volume, order fulfillment counts, and average item price
CREATE OR REPLACE VIEW analytics.vw_seller_performance AS
SELECT 
    ds.seller_id,
    ds.seller_city,
    ds.seller_state,
    COUNT(DISTINCT foi.order_id) AS total_fulfilled_orders,
    COUNT(foi.order_item_fact_key) AS total_items_sold,
    SUM(foi.price) AS total_merchant_sales,
    SUM(foi.freight_value) AS total_merchant_freight,
    ROUND(AVG(foi.price), 2) AS average_item_price
FROM warehouse.dim_seller ds
JOIN warehouse.fact_order_items foi ON ds.seller_key = foi.seller_key
GROUP BY ds.seller_id, ds.seller_city, ds.seller_state;

COMMENT ON VIEW analytics.vw_seller_performance IS 'Seller performance, product volume fulfillment, and gross sales';

-- 6. vw_delivery_performance
-- Logistics SLAs, delivery duration in days, on-time percentage by state
CREATE OR REPLACE VIEW analytics.vw_delivery_performance AS
SELECT 
    dc.customer_state AS destination_state,
    COUNT(fo.order_id) AS total_delivered_orders,
    COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END) AS on_time_orders,
    COUNT(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1 END) AS late_orders,
    ROUND(
        (COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(CASE WHEN fo.is_delivered_on_time IS NOT NULL THEN 1 END), 0) * 100), 2
    ) AS on_time_delivery_rate_pct,
    ROUND(AVG(fo.delivery_duration_days), 2) AS avg_delivery_days,
    ROUND(AVG(fo.estimated_difference_days), 2) AS avg_days_ahead_of_schedule
FROM warehouse.fact_orders fo
JOIN warehouse.dim_customer dc ON fo.customer_key = dc.customer_key
WHERE fo.order_status = 'delivered'
GROUP BY dc.customer_state;

COMMENT ON VIEW analytics.vw_delivery_performance IS 'Logistics SLAs, delivery duration in days, and on-time compliance rates by state';

-- 7. vw_payment_summary
-- Payment method distribution, installment cohorts, and total transaction values
CREATE OR REPLACE VIEW analytics.vw_payment_summary AS
SELECT 
    dpt.payment_type_name,
    dpt.is_cash_equivalent,
    COUNT(DISTINCT fp.order_id) AS total_orders,
    COUNT(fp.payment_fact_key) AS total_transactions,
    SUM(fp.payment_value) AS total_transacted_value,
    ROUND(AVG(fp.payment_value), 2) AS average_transaction_value,
    ROUND(AVG(fp.payment_installments), 1) AS average_installments
FROM warehouse.fact_payments fp
JOIN warehouse.dim_payment_type dpt ON fp.payment_type_key = dpt.payment_type_key
GROUP BY dpt.payment_type_name, dpt.is_cash_equivalent;

COMMENT ON VIEW analytics.vw_payment_summary IS 'Payment tender distribution, installment behavior, and transacted amounts';

-- 8. vw_review_summary
-- Customer satisfaction scores (CSAT), comment lengths, and response times
CREATE OR REPLACE VIEW analytics.vw_review_summary AS
SELECT 
    fr.review_score,
    COUNT(fr.review_fact_key) AS total_reviews,
    ROUND(COUNT(fr.review_fact_key)::NUMERIC / SUM(COUNT(fr.review_fact_key)) OVER () * 100, 2) AS percentage_of_reviews,
    COUNT(CASE WHEN fr.has_comment_title = TRUE THEN 1 END) AS reviews_with_title,
    COUNT(CASE WHEN fr.has_comment_message = TRUE THEN 1 END) AS reviews_with_comment,
    ROUND(AVG(fr.review_response_time_hours), 2) AS avg_response_time_hours
FROM warehouse.fact_reviews fr
GROUP BY fr.review_score;

COMMENT ON VIEW analytics.vw_review_summary IS 'Review score distributions, comment engagement rates, and survey response latency';

-- 9. vw_geographic_performance
-- Geographic distribution of orders, customers, product spend, and average freight
CREATE OR REPLACE VIEW analytics.vw_geographic_performance AS
SELECT 
    dc.customer_state,
    dc.customer_city,
    COUNT(DISTINCT dc.customer_unique_id) AS total_unique_customers,
    COUNT(DISTINCT fo.order_id) AS total_orders,
    SUM(fo.total_order_value) AS total_merchandise_spend,
    SUM(fo.total_freight_value) AS total_freight_spend,
    ROUND(AVG(fo.total_order_value), 2) AS average_order_value,
    ROUND(AVG(fo.total_freight_value), 2) AS average_freight_per_order
FROM warehouse.dim_customer dc
JOIN warehouse.fact_orders fo ON dc.customer_key = fo.customer_key
GROUP BY dc.customer_state, dc.customer_city;

COMMENT ON VIEW analytics.vw_geographic_performance IS 'Geographic order distribution, regional spend, and freight cost benchmarks';
