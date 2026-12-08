-- ==============================================================================
-- Unit Test Suite: test_kpi_calculations.sql
-- Description: Verifies mathematical accuracy of KPI formulas on a synthetic
--              known dataset with deterministic expected values.
-- ==============================================================================

BEGIN;

-- 1. Create Temporary In-Memory Schema for Isolated KPI Testing
CREATE TEMPORARY TABLE test_orders (
    order_id VARCHAR(10) PRIMARY KEY,
    customer_id VARCHAR(10),
    order_status VARCHAR(20),
    purchase_date DATE,
    delivered_date DATE,
    estimated_date DATE,
    order_item_count INT,
    total_order_value NUMERIC(10, 2),
    total_freight_value NUMERIC(10, 2)
);

CREATE TEMPORARY TABLE test_reviews (
    review_id VARCHAR(10) PRIMARY KEY,
    order_id VARCHAR(10),
    review_score INT
);

-- 2. Insert Known Test Data
-- Order 1: Delivered, on-time (purchase 2018-05-01, delivered 2018-05-10, estimated 2018-05-15, value 100.00, freight 20.00)
-- Order 2: Delivered, late (purchase 2018-05-02, delivered 2018-05-20, estimated 2018-05-15, value 200.00, freight 30.00)
-- Order 3: Canceled (value 50.00, freight 10.00) -> Must be excluded from revenue!
-- Order 4: Delivered, on-time (purchase 2018-06-01, delivered 2018-06-05, estimated 2018-06-10, value 300.00, freight 40.00)
INSERT INTO test_orders VALUES 
    ('ord_1', 'cust_1', 'delivered', '2018-05-01', '2018-05-10', '2018-05-15', 1, 100.00, 20.00),
    ('ord_2', 'cust_2', 'delivered', '2018-05-02', '2018-05-20', '2018-05-15', 2, 200.00, 30.00),
    ('ord_3', 'cust_1', 'canceled',  '2018-05-03', NULL,         '2018-05-10', 1, 50.00,  10.00),
    ('ord_4', 'cust_1', 'delivered', '2018-06-01', '2018-06-05', '2018-06-10', 3, 300.00, 40.00);

-- Reviews: Score 5, Score 3, Score 4 -> Average = (5 + 3 + 4) / 3 = 4.00
INSERT INTO test_reviews VALUES
    ('rev_1', 'ord_1', 5),
    ('rev_2', 'ord_2', 3),
    ('rev_3', 'ord_4', 4);

-- 3. Run KPI Calculations and Compare with Expected Values
WITH kpi_test_results AS (
    SELECT 
        -- Total Revenue: ord_1 (100) + ord_2 (200) + ord_4 (300) = 600.00 (ord_3 canceled excluded!)
        SUM(CASE WHEN order_status != 'canceled' THEN total_order_value END) AS calc_total_revenue,
        -- Total Valid Orders: 3
        COUNT(DISTINCT CASE WHEN order_status != 'canceled' THEN order_id END) AS calc_total_orders,
        -- Average Order Value: 600.00 / 3 = 200.00
        ROUND(
            SUM(CASE WHEN order_status != 'canceled' THEN total_order_value END) /
            NULLIF(COUNT(DISTINCT CASE WHEN order_status != 'canceled' THEN order_id END), 0), 2
        ) AS calc_aov,
        -- On-time rate: 2 on-time out of 3 delivered = 2/3 * 100 = 66.67%
        ROUND(
            COUNT(CASE WHEN delivered_date <= estimated_date THEN 1 END)::NUMERIC / 
            COUNT(CASE WHEN delivered_date IS NOT NULL THEN 1 END) * 100.0, 2
        ) AS calc_on_time_rate,
        -- Cancellation rate: 1 canceled out of 4 total = 1/4 * 100 = 25.00%
        ROUND(
            COUNT(CASE WHEN order_status = 'canceled' THEN 1 END)::NUMERIC / 
            COUNT(*) * 100.0, 2
        ) AS calc_cancel_rate,
        -- Average CSAT: (5 + 3 + 4) / 3 = 4.00
        (SELECT ROUND(AVG(review_score), 2) FROM test_reviews) AS calc_avg_csat
    FROM test_orders
)
SELECT 
    calc_total_revenue,
    calc_total_orders,
    calc_aov,
    calc_on_time_rate,
    calc_cancel_rate,
    calc_avg_csat,
    -- Assertions:
    CASE WHEN calc_total_revenue = 600.00 THEN 'PASSED' ELSE 'FAILED' END AS test_revenue_assertion,
    CASE WHEN calc_total_orders = 3 THEN 'PASSED' ELSE 'FAILED' END AS test_orders_assertion,
    CASE WHEN calc_aov = 200.00 THEN 'PASSED' ELSE 'FAILED' END AS test_aov_assertion,
    CASE WHEN calc_on_time_rate = 66.67 THEN 'PASSED' ELSE 'FAILED' END AS test_ontime_assertion,
    CASE WHEN calc_cancel_rate = 25.00 THEN 'PASSED' ELSE 'FAILED' END AS test_cancel_assertion,
    CASE WHEN calc_avg_csat = 4.00 THEN 'PASSED' ELSE 'FAILED' END AS test_csat_assertion
FROM kpi_test_results;

ROLLBACK;
