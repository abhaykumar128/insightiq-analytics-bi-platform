-- ==============================================================================
-- Migration: 002_create_staging_tables.sql
-- Description: Staging tables for Olist Brazilian E-Commerce dataset
-- Schema: staging
-- ==============================================================================

-- 1. stg_customers: Ingested from olist_customers_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_customers (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL,
    customer_unique_id VARCHAR(32) NOT NULL,
    customer_zip_code_prefix VARCHAR(10) NOT NULL,
    customer_city VARCHAR(100) NOT NULL,
    customer_state VARCHAR(10) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_customers_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_customers_cust_id ON staging.stg_customers(customer_id);
CREATE INDEX IF NOT EXISTS idx_stg_customers_unique_id ON staging.stg_customers(customer_unique_id);

-- 2. stg_orders: Ingested from olist_orders_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_orders (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL,
    customer_id VARCHAR(32) NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    order_purchase_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    order_approved_at TIMESTAMP WITH TIME ZONE,
    order_delivered_carrier_date TIMESTAMP WITH TIME ZONE,
    order_delivered_customer_date TIMESTAMP WITH TIME ZONE,
    order_estimated_delivery_date TIMESTAMP WITH TIME ZONE NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_orders_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_orders_order_id ON staging.stg_orders(order_id);
CREATE INDEX IF NOT EXISTS idx_stg_orders_customer_id ON staging.stg_orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_stg_orders_purchase_ts ON staging.stg_orders(order_purchase_timestamp);

-- 3. stg_order_items: Ingested from olist_order_items_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_order_items (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL,
    order_item_id INT NOT NULL,
    product_id VARCHAR(32) NOT NULL,
    seller_id VARCHAR(32) NOT NULL,
    shipping_limit_date TIMESTAMP WITH TIME ZONE NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    freight_value NUMERIC(10, 2) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_order_items_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_order_items_order_item ON staging.stg_order_items(order_id, order_item_id);
CREATE INDEX IF NOT EXISTS idx_stg_order_items_product_id ON staging.stg_order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_stg_order_items_seller_id ON staging.stg_order_items(seller_id);

-- 4. stg_products: Ingested from olist_products_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_products (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id VARCHAR(32) NOT NULL,
    product_category_name VARCHAR(100),
    product_name_length INT,
    product_description_length INT,
    product_photos_qty INT,
    product_weight_g NUMERIC(10, 2),
    product_length_cm NUMERIC(10, 2),
    product_height_cm NUMERIC(10, 2),
    product_width_cm NUMERIC(10, 2),
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_products_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_products_product_id ON staging.stg_products(product_id);
CREATE INDEX IF NOT EXISTS idx_stg_products_category ON staging.stg_products(product_category_name);

-- 5. stg_sellers: Ingested from olist_sellers_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_sellers (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    seller_id VARCHAR(32) NOT NULL,
    seller_zip_code_prefix VARCHAR(10) NOT NULL,
    seller_city VARCHAR(100) NOT NULL,
    seller_state VARCHAR(10) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_sellers_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_sellers_seller_id ON staging.stg_sellers(seller_id);

-- 6. stg_payments: Ingested from olist_order_payments_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_payments (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL,
    payment_sequential INT NOT NULL,
    payment_type VARCHAR(20) NOT NULL,
    payment_installments INT NOT NULL,
    payment_value NUMERIC(10, 2) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_order_payments_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_payments_order_seq ON staging.stg_payments(order_id, payment_sequential);
CREATE INDEX IF NOT EXISTS idx_stg_payments_type ON staging.stg_payments(payment_type);

-- 7. stg_reviews: Ingested from olist_order_reviews_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_reviews (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    review_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NOT NULL,
    review_score INT NOT NULL,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP WITH TIME ZONE NOT NULL,
    review_answer_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_order_reviews_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_reviews_review_order ON staging.stg_reviews(review_id, order_id);

-- 8. stg_geolocation: Ingested from olist_geolocation_dataset.csv
CREATE TABLE IF NOT EXISTS staging.stg_geolocation (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    geolocation_zip_code_prefix VARCHAR(10) NOT NULL,
    geolocation_lat NUMERIC(10, 6) NOT NULL,
    geolocation_lng NUMERIC(10, 6) NOT NULL,
    geolocation_city VARCHAR(100) NOT NULL,
    geolocation_state VARCHAR(10) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'olist_geolocation_dataset.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_geo_zip ON staging.stg_geolocation(geolocation_zip_code_prefix);

-- 9. stg_category_translation: Ingested from product_category_name_translation.csv
CREATE TABLE IF NOT EXISTS staging.stg_category_translation (
    raw_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_category_name VARCHAR(100) NOT NULL,
    product_category_name_english VARCHAR(100) NOT NULL,
    ingested_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    source_file VARCHAR(255) DEFAULT 'product_category_name_translation.csv' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stg_cat_trans_pt ON staging.stg_category_translation(product_category_name);
