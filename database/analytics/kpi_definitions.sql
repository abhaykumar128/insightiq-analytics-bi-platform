-- ==============================================================================
-- Reusable Business KPI Engine: kpi_definitions.sql
-- Schema: analytics
-- Description: Standardized SQL business metrics ensuring identical definitions
--              across all dashboards, reporting tools, and backend API endpoints.
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. SALES KPIS: Daily and Monthly Performance with Safe MoM Growth
-- ------------------------------------------------------------------------------

-- Daily Sales Performance
CREATE OR REPLACE VIEW analytics.kpi_sales_daily AS
SELECT 
    d.full_date,
    d.year,
    d.month,
    d.quarter,
    d.day_name,
    d.is_weekend,
    COUNT(DISTINCT CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_id END) AS total_orders,
    COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_item_count END), 0) AS total_units_sold,
    COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_order_value END), 0.00) AS total_revenue,
    COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_freight_value END), 0.00) AS total_freight_value,
    COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN (fo.total_order_value + fo.total_freight_value) END), 0.00) AS gross_merchandise_value,
    ROUND(
        COALESCE(
            SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_order_value END) /
            NULLIF(COUNT(DISTINCT CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_id END), 0),
            0.00
        ), 2
    ) AS average_order_value
FROM warehouse.dim_date d
LEFT JOIN warehouse.fact_orders fo ON d.date_key = fo.purchase_date_key
GROUP BY d.full_date, d.year, d.month, d.quarter, d.day_name, d.is_weekend;

COMMENT ON VIEW analytics.kpi_sales_daily IS 'Daily sales KPIs excluding canceled and unavailable orders';

-- Monthly Sales Performance & Month-over-Month (MoM) Growth
CREATE OR REPLACE VIEW analytics.kpi_sales_monthly AS
WITH monthly_base AS (
    SELECT 
        d.year,
        d.month,
        d.year || '-' || LPAD(d.month::TEXT, 2, '0') AS year_month,
        d.quarter,
        COUNT(DISTINCT CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_id END) AS total_orders,
        COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_item_count END), 0) AS total_units_sold,
        COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_order_value END), 0.00) AS monthly_revenue,
        COALESCE(SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_freight_value END), 0.00) AS monthly_freight,
        ROUND(
            COALESCE(
                SUM(CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.total_order_value END) /
                NULLIF(COUNT(DISTINCT CASE WHEN fo.order_status NOT IN ('canceled', 'unavailable') THEN fo.order_id END), 0),
                0.00
            ), 2
        ) AS average_order_value
    FROM warehouse.dim_date d
    JOIN warehouse.fact_orders fo ON d.date_key = fo.purchase_date_key
    GROUP BY d.year, d.month, d.quarter
)
SELECT 
    year,
    month,
    year_month,
    quarter,
    total_orders,
    total_units_sold,
    monthly_revenue,
    monthly_freight,
    average_order_value,
    -- Prior Month Comparison via Window Function
    LAG(monthly_revenue, 1) OVER (ORDER BY year, month) AS prior_month_revenue,
    -- Safe Growth Calculation: Returns NULL if prior month is missing or zero
    CASE 
        WHEN LAG(monthly_revenue, 1) OVER (ORDER BY year, month) IS NULL 
             OR LAG(monthly_revenue, 1) OVER (ORDER BY year, month) = 0 THEN NULL
        ELSE ROUND(
            ((monthly_revenue - LAG(monthly_revenue, 1) OVER (ORDER BY year, month)) / 
            LAG(monthly_revenue, 1) OVER (ORDER BY year, month) * 100.0), 2
        )
    END AS revenue_growth_mom_pct
FROM monthly_base;

COMMENT ON VIEW analytics.kpi_sales_monthly IS 'Monthly sales volume, revenue, AOV, and Month-over-Month growth rates';

-- ------------------------------------------------------------------------------
-- 2. CUSTOMER KPIS: Acquisition, Retention, and Cohorts
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_customer_cohorts AS
WITH customer_order_history AS (
    SELECT 
        dc.customer_unique_id,
        MIN(fo.order_purchase_timestamp) AS first_order_date,
        COUNT(DISTINCT fo.order_id) AS lifetime_orders,
        SUM(fo.total_order_value) AS lifetime_spend
    FROM warehouse.dim_customer dc
    JOIN warehouse.fact_orders fo ON dc.customer_key = fo.customer_key
    WHERE fo.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY dc.customer_unique_id
),
monthly_cohorts AS (
    SELECT 
        TO_CHAR(first_order_date, 'YYYY-MM') AS acquisition_month,
        COUNT(DISTINCT customer_unique_id) AS new_customers_acquired,
        COUNT(DISTINCT CASE WHEN lifetime_orders > 1 THEN customer_unique_id END) AS repeat_customers_count,
        SUM(lifetime_orders) AS total_orders_placed,
        SUM(lifetime_spend) AS total_cohort_spend
    FROM customer_order_history
    GROUP BY TO_CHAR(first_order_date, 'YYYY-MM')
)
SELECT 
    acquisition_month,
    new_customers_acquired,
    repeat_customers_count,
    ROUND(
        (repeat_customers_count::NUMERIC / NULLIF(new_customers_acquired, 0) * 100.0), 2
    ) AS repeat_customer_rate_pct,
    ROUND(
        (total_orders_placed::NUMERIC / NULLIF(new_customers_acquired, 0)), 2
    ) AS orders_per_customer,
    ROUND(
        (total_cohort_spend / NULLIF(new_customers_acquired, 0)), 2
    ) AS customer_lifetime_value
FROM monthly_cohorts;

COMMENT ON VIEW analytics.kpi_customer_cohorts IS 'Customer acquisition cohorts, repeat buyer rates, and lifetime orders';

-- ------------------------------------------------------------------------------
-- 3. PRODUCT KPIS: Category Ranking & Sales Contribution
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_product_categories AS
WITH category_metrics AS (
    SELECT 
        COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown') AS category_name,
        COUNT(DISTINCT foi.order_id) AS total_orders,
        COUNT(foi.order_item_fact_key) AS total_units_sold,
        SUM(foi.price) AS category_revenue,
        SUM(foi.freight_value) AS category_freight,
        ROUND(AVG(foi.price), 2) AS average_unit_price
    FROM warehouse.fact_order_items foi
    JOIN warehouse.dim_product dp ON foi.product_key = dp.product_key
    JOIN warehouse.fact_orders fo ON foi.order_fact_key = fo.order_fact_key
    WHERE fo.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown')
),
total_revenue_benchmark AS (
    SELECT SUM(category_revenue) AS grand_total_revenue FROM category_metrics
)
SELECT 
    cm.category_name,
    cm.total_orders,
    cm.total_units_sold,
    cm.category_revenue,
    cm.category_freight,
    cm.average_unit_price,
    ROUND((cm.category_revenue / NULLIF(trb.grand_total_revenue, 0) * 100.0), 2) AS sales_contribution_pct,
    DENSE_RANK() OVER (ORDER BY cm.category_revenue DESC) AS category_revenue_rank,
    DENSE_RANK() OVER (ORDER BY cm.total_units_sold DESC) AS category_volume_rank
FROM category_metrics cm
CROSS JOIN total_revenue_benchmark trb;

COMMENT ON VIEW analytics.kpi_product_categories IS 'Product category performance, Pareto sales contribution, and volume rankings';

-- ------------------------------------------------------------------------------
-- 4. OPERATIONAL KPIS: Logistics, Delivery Durations, and Order Cancellation
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_operational_delivery AS
SELECT 
    TO_CHAR(fo.order_purchase_timestamp, 'YYYY-MM') AS report_month,
    COUNT(fo.order_id) AS total_orders_placed,
    COUNT(CASE WHEN fo.order_status = 'delivered' THEN 1 END) AS delivered_orders_count,
    COUNT(CASE WHEN fo.order_status = 'canceled' THEN 1 END) AS canceled_orders_count,
    ROUND(
        (COUNT(CASE WHEN fo.order_status = 'canceled' THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(fo.order_id), 0) * 100.0), 2
    ) AS cancellation_rate_pct,
    -- On-time & Late Delivery Rates (evaluated strictly on delivered orders with SLA estimates)
    COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END) AS on_time_deliveries,
    COUNT(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1 END) AS late_deliveries,
    ROUND(
        (COUNT(CASE WHEN fo.is_delivered_on_time = TRUE THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(CASE WHEN fo.is_delivered_on_time IS NOT NULL THEN 1 END), 0) * 100.0), 2
    ) AS on_time_delivery_rate_pct,
    ROUND(
        (COUNT(CASE WHEN fo.is_delivered_on_time = FALSE THEN 1 END)::NUMERIC / 
        NULLIF(COUNT(CASE WHEN fo.is_delivered_on_time IS NOT NULL THEN 1 END), 0) * 100.0), 2
    ) AS late_delivery_rate_pct,
    ROUND(AVG(fo.delivery_duration_days), 2) AS average_delivery_duration_days,
    ROUND(AVG(fo.estimated_difference_days), 2) AS average_days_ahead_of_estimate,
    SUM(fo.total_freight_value) AS total_freight_charged
FROM warehouse.fact_orders fo
GROUP BY TO_CHAR(fo.order_purchase_timestamp, 'YYYY-MM');

COMMENT ON VIEW analytics.kpi_operational_delivery IS 'Operational delivery KPIs: SLAs, cancellation rates, and transit durations';

-- ------------------------------------------------------------------------------
-- 5. PAYMENT KPIS: Method Distribution and Installment Profiles
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_payment_methods AS
WITH payment_totals AS (
    SELECT SUM(payment_value) AS grand_total_payments FROM warehouse.fact_payments
)
SELECT 
    dpt.payment_type_name,
    dpt.is_cash_equivalent,
    COUNT(DISTINCT fp.order_id) AS total_orders,
    COUNT(fp.payment_fact_key) AS total_transactions,
    SUM(fp.payment_value) AS total_payment_value,
    ROUND(
        (SUM(fp.payment_value) / NULLIF(pt.grand_total_payments, 0) * 100.0), 2
    ) AS payment_method_share_pct,
    ROUND(AVG(fp.payment_value), 2) AS average_payment_value,
    ROUND(AVG(fp.payment_installments), 1) AS average_installments
FROM warehouse.fact_payments fp
JOIN warehouse.dim_payment_type dpt ON fp.payment_type_key = dpt.payment_type_key
CROSS JOIN payment_totals pt
GROUP BY dpt.payment_type_name, dpt.is_cash_equivalent, pt.grand_total_payments;

COMMENT ON VIEW analytics.kpi_payment_methods IS 'Payment tender adoption rates, transaction volume, and installment averages';

-- ------------------------------------------------------------------------------
-- 6. REVIEW & CSAT KPIS: Score Distributions and Category Ratings
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_review_metrics AS
SELECT 
    fr.review_score,
    COUNT(fr.review_fact_key) AS review_count,
    ROUND(
        (COUNT(fr.review_fact_key)::NUMERIC / SUM(COUNT(fr.review_fact_key)) OVER () * 100.0), 2
    ) AS score_distribution_pct,
    COUNT(CASE WHEN fr.has_comment_title = TRUE OR fr.has_comment_message = TRUE THEN 1 END) AS reviews_with_text,
    ROUND(
        (COUNT(CASE WHEN fr.has_comment_title = TRUE OR fr.has_comment_message = TRUE THEN 1 END)::NUMERIC / 
        COUNT(fr.review_fact_key) * 100.0), 2
    ) AS comment_engagement_rate_pct,
    ROUND(AVG(fr.review_response_time_hours), 1) AS avg_response_time_hours
FROM warehouse.fact_reviews fr
GROUP BY fr.review_score;

COMMENT ON VIEW analytics.kpi_review_metrics IS 'Customer satisfaction review distributions, sentiment engagement, and response latency';

-- Review Score by Product Category
CREATE OR REPLACE VIEW analytics.kpi_review_by_category AS
SELECT 
    COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown') AS category_name,
    COUNT(fr.review_fact_key) AS total_reviews,
    ROUND(AVG(fr.review_score), 2) AS average_review_score,
    COUNT(CASE WHEN fr.review_score >= 4 THEN 1 END) AS positive_reviews_count,
    ROUND(
        (COUNT(CASE WHEN fr.review_score >= 4 THEN 1 END)::NUMERIC / NULLIF(COUNT(fr.review_fact_key), 0) * 100.0), 2
    ) AS csat_positive_rate_pct
FROM warehouse.fact_reviews fr
JOIN warehouse.fact_orders fo ON fr.order_fact_key = fo.order_fact_key
JOIN warehouse.fact_order_items foi ON fo.order_fact_key = foi.order_fact_key
JOIN warehouse.dim_product dp ON foi.product_key = dp.product_key
GROUP BY COALESCE(dp.product_category_name_english, dp.product_category_name, 'Unknown');

COMMENT ON VIEW analytics.kpi_review_by_category IS 'Average CSAT score and positive review rates by product category';

-- ------------------------------------------------------------------------------
-- 7. EXECUTIVE SUMMARY VIEW: Unified High-Level Dashboard KPI Card
-- ------------------------------------------------------------------------------

CREATE OR REPLACE VIEW analytics.kpi_executive_summary AS
SELECT 
    (SELECT COALESCE(SUM(total_order_value), 0.00) FROM warehouse.fact_orders WHERE order_status NOT IN ('canceled', 'unavailable')) AS total_net_merchandise_revenue,
    (SELECT COALESCE(SUM(total_freight_value), 0.00) FROM warehouse.fact_orders WHERE order_status NOT IN ('canceled', 'unavailable')) AS total_freight_revenue,
    (SELECT COUNT(DISTINCT order_id) FROM warehouse.fact_orders WHERE order_status NOT IN ('canceled', 'unavailable')) AS total_valid_orders,
    (SELECT COUNT(DISTINCT customer_unique_id) FROM warehouse.dim_customer) AS total_customers_registered,
    (SELECT ROUND(AVG(total_order_value), 2) FROM warehouse.fact_orders WHERE order_status NOT IN ('canceled', 'unavailable')) AS overall_average_order_value,
    (SELECT ROUND(AVG(delivery_duration_days), 2) FROM warehouse.fact_orders WHERE order_status = 'delivered') AS avg_delivery_duration_days,
    (SELECT ROUND(COUNT(CASE WHEN is_delivered_on_time = TRUE THEN 1 END)::NUMERIC / NULLIF(COUNT(CASE WHEN is_delivered_on_time IS NOT NULL THEN 1 END), 0) * 100.0, 2) FROM warehouse.fact_orders) AS on_time_delivery_rate_pct,
    (SELECT ROUND(AVG(review_score), 2) FROM warehouse.fact_reviews) AS average_csat_score;

COMMENT ON VIEW analytics.kpi_executive_summary IS 'Executive-level summary KPI indicators for instant dashboard scorecards';
