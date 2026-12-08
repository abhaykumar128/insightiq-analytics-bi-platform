-- ==============================================================================
-- Master Transformation Runner: run_all_transformations.sql
-- Description: Executes all dimensional and fact transformations sequentially
-- ==============================================================================

BEGIN;

-- 1. Populate Conformed Dimensions
\i 01_populate_dim_date.sql
\i 02_populate_dim_geography.sql
\i 03_populate_dim_payment_type.sql
\i 04_populate_dim_customer.sql
\i 05_populate_dim_seller.sql
\i 06_populate_dim_product.sql

-- 2. Populate Fact Tables (Orders must precede items, payments, and reviews)
\i 07_populate_fact_orders.sql
\i 08_populate_fact_order_items.sql
\i 09_populate_fact_payments.sql
\i 10_populate_fact_reviews.sql

COMMIT;
