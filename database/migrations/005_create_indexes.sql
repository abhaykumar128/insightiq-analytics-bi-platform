-- ==============================================================================
-- Migration: 005_create_indexes.sql
-- Description: Indexes for joins, reporting filters, and analytical queries
-- Schemas: warehouse
-- ==============================================================================

-- 1. fact_orders Indexes (High-frequency reporting filters & joins)
CREATE INDEX IF NOT EXISTS idx_fact_orders_customer_key ON warehouse.fact_orders(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_purchase_date_key ON warehouse.fact_orders(purchase_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_delivered_cust_date_key ON warehouse.fact_orders(delivered_customer_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_status ON warehouse.fact_orders(order_status);
CREATE INDEX IF NOT EXISTS idx_fact_orders_purchase_ts ON warehouse.fact_orders(order_purchase_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_fact_orders_on_time ON warehouse.fact_orders(is_delivered_on_time) WHERE is_delivered_on_time IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_fact_orders_composite_status_date ON warehouse.fact_orders(order_status, purchase_date_key);

-- 2. fact_order_items Indexes (Product, Seller, and Revenue rollups)
CREATE INDEX IF NOT EXISTS idx_fact_order_items_order_fact_key ON warehouse.fact_order_items(order_fact_key);
CREATE INDEX IF NOT EXISTS idx_fact_order_items_product_key ON warehouse.fact_order_items(product_key);
CREATE INDEX IF NOT EXISTS idx_fact_order_items_seller_key ON warehouse.fact_order_items(seller_key);
CREATE INDEX IF NOT EXISTS idx_fact_order_items_customer_key ON warehouse.fact_order_items(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_order_items_purchase_date_key ON warehouse.fact_order_items(purchase_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_order_items_product_seller ON warehouse.fact_order_items(product_key, seller_key);

-- 3. fact_payments Indexes (Payment method analytics & installment cohorts)
CREATE INDEX IF NOT EXISTS idx_fact_payments_order_fact_key ON warehouse.fact_payments(order_fact_key);
CREATE INDEX IF NOT EXISTS idx_fact_payments_customer_key ON warehouse.fact_payments(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_payments_type_key ON warehouse.fact_payments(payment_type_key);
CREATE INDEX IF NOT EXISTS idx_fact_payments_date_key ON warehouse.fact_payments(payment_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_payments_composite_type_value ON warehouse.fact_payments(payment_type_key, payment_value);

-- 4. fact_reviews Indexes (CSAT scores and sentiment filtering)
CREATE INDEX IF NOT EXISTS idx_fact_reviews_order_fact_key ON warehouse.fact_reviews(order_fact_key);
CREATE INDEX IF NOT EXISTS idx_fact_reviews_customer_key ON warehouse.fact_reviews(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_reviews_score ON warehouse.fact_reviews(review_score);
CREATE INDEX IF NOT EXISTS idx_fact_reviews_creation_date_key ON warehouse.fact_reviews(review_creation_date_key);

-- 5. Dimension Indexes (Search, filtering, and SCD Type 2 querying)
CREATE INDEX IF NOT EXISTS idx_dim_customer_unique_id ON warehouse.dim_customer(customer_unique_id);
CREATE INDEX IF NOT EXISTS idx_dim_customer_id ON warehouse.dim_customer(customer_id);
CREATE INDEX IF NOT EXISTS idx_dim_customer_geography ON warehouse.dim_customer(geography_key);
CREATE INDEX IF NOT EXISTS idx_dim_customer_state_city ON warehouse.dim_customer(customer_state, customer_city);
CREATE INDEX IF NOT EXISTS idx_dim_customer_current ON warehouse.dim_customer(customer_unique_id) WHERE is_current = TRUE;

CREATE INDEX IF NOT EXISTS idx_dim_seller_id ON warehouse.dim_seller(seller_id);
CREATE INDEX IF NOT EXISTS idx_dim_seller_geography ON warehouse.dim_seller(geography_key);
CREATE INDEX IF NOT EXISTS idx_dim_seller_state_city ON warehouse.dim_seller(seller_state, seller_city);
CREATE INDEX IF NOT EXISTS idx_dim_seller_current ON warehouse.dim_seller(seller_id) WHERE is_current = TRUE;

CREATE INDEX IF NOT EXISTS idx_dim_product_id ON warehouse.dim_product(product_id);
CREATE INDEX IF NOT EXISTS idx_dim_product_category_eng ON warehouse.dim_product(product_category_name_english);
CREATE INDEX IF NOT EXISTS idx_dim_product_category_pt ON warehouse.dim_product(product_category_name);
CREATE INDEX IF NOT EXISTS idx_dim_product_current ON warehouse.dim_product(product_id) WHERE is_current = TRUE;

CREATE INDEX IF NOT EXISTS idx_dim_geography_zip ON warehouse.dim_geography(zip_code_prefix);
CREATE INDEX IF NOT EXISTS idx_dim_geography_state_city ON warehouse.dim_geography(state, city);

CREATE INDEX IF NOT EXISTS idx_dim_date_year_month ON warehouse.dim_date(year, month);
CREATE INDEX IF NOT EXISTS idx_dim_date_quarter ON warehouse.dim_date(year, quarter);
CREATE INDEX IF NOT EXISTS idx_dim_date_full_date ON warehouse.dim_date(full_date);
