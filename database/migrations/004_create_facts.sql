-- ==============================================================================
-- Migration: 004_create_facts.sql
-- Description: Core Fact Tables for Olist E-Commerce Data Warehouse
-- Schema: warehouse
-- Includes: fact_orders, fact_order_items, fact_payments, fact_reviews
-- 
-- GRAIN ARCHITECTURE & ANTI-DOUBLE-COUNTING RULES:
-- 1. fact_orders: Grain = 1 row per order_id. Stores pre-aggregated order totals.
-- 2. fact_order_items: Grain = 1 row per (order_id, order_item_id). Line item details.
-- 3. fact_payments: Grain = 1 row per (order_id, payment_sequential). Payment splits.
-- 4. fact_reviews: Grain = 1 row per (review_id, order_id). Feedback surveys.
--
-- Never join fact_order_items directly to fact_payments in a single Cartesian query.
-- Aggregate each fact table independently before joining at the order level.
-- ==============================================================================

-- 1. fact_orders
-- GRAIN: One row per distinct sales order (order_id)
CREATE TABLE IF NOT EXISTS warehouse.fact_orders (
    order_fact_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL UNIQUE,          -- Degenerate dimension & natural key
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    
    -- Role-Playing Date Dimension Keys
    purchase_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    approved_date_key INT REFERENCES warehouse.dim_date(date_key),
    delivered_carrier_date_key INT REFERENCES warehouse.dim_date(date_key),
    delivered_customer_date_key INT REFERENCES warehouse.dim_date(date_key),
    estimated_delivery_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    
    -- Order Attributes & Timestamps
    order_status VARCHAR(20) NOT NULL,
    order_purchase_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    order_approved_at TIMESTAMP WITH TIME ZONE,
    order_delivered_carrier_date TIMESTAMP WITH TIME ZONE,
    order_delivered_customer_date TIMESTAMP WITH TIME ZONE,
    order_estimated_delivery_date TIMESTAMP WITH TIME ZONE NOT NULL,
    
    -- Consolidated Order-Level Additive Metrics (prevents fan-out joins)
    order_item_count INT DEFAULT 1 NOT NULL,
    total_order_value NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    total_freight_value NUMERIC(12, 2) NOT NULL DEFAULT 0.00,
    
    -- Operational & Delivery Performance KPIs
    delivery_duration_days NUMERIC(8, 2),          -- delivered_customer_date - order_purchase_timestamp
    estimated_difference_days NUMERIC(8, 2),        -- order_estimated_delivery_date - delivered_customer_date
    is_delivered_on_time BOOLEAN,                  -- delivered_customer_date <= estimated_delivery_date
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE warehouse.fact_orders IS 'Order fact table at the grain of 1 row per order_id with consolidated financials and delivery KPIs';

-- 2. fact_order_items
-- GRAIN: One row per individual line item (order_id, order_item_id)
CREATE TABLE IF NOT EXISTS warehouse.fact_order_items (
    order_item_fact_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL,
    order_item_id INT NOT NULL,
    
    -- Foreign Keys to Dimension and Order Fact
    order_fact_key BIGINT NOT NULL REFERENCES warehouse.fact_orders(order_fact_key) ON DELETE CASCADE,
    product_key BIGINT NOT NULL REFERENCES warehouse.dim_product(product_key),
    seller_key BIGINT NOT NULL REFERENCES warehouse.dim_seller(seller_key),
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    shipping_limit_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    purchase_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    
    shipping_limit_date TIMESTAMP WITH TIME ZONE NOT NULL,
    
    -- Item Financial Metrics
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    freight_value NUMERIC(10, 2) NOT NULL CHECK (freight_value >= 0),
    total_item_value NUMERIC(10, 2) GENERATED ALWAYS AS (price + freight_value) STORED,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    
    CONSTRAINT uq_order_item_grain UNIQUE (order_id, order_item_id)
);
COMMENT ON TABLE warehouse.fact_order_items IS 'Line item grain fact table capturing item price, freight, product, seller, and shipping SLAs';

-- 3. fact_payments
-- GRAIN: One row per payment installment / tender sequence (order_id, payment_sequential)
CREATE TABLE IF NOT EXISTS warehouse.fact_payments (
    payment_fact_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id VARCHAR(32) NOT NULL,
    payment_sequential INT NOT NULL,
    
    -- Foreign Keys
    order_fact_key BIGINT NOT NULL REFERENCES warehouse.fact_orders(order_fact_key) ON DELETE CASCADE,
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    payment_type_key INT NOT NULL REFERENCES warehouse.dim_payment_type(payment_type_key),
    payment_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    
    -- Payment Metrics
    payment_installments INT NOT NULL CHECK (payment_installments >= 0),
    payment_value NUMERIC(10, 2) NOT NULL CHECK (payment_value >= 0),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    
    CONSTRAINT uq_payment_grain UNIQUE (order_id, payment_sequential)
);
COMMENT ON TABLE warehouse.fact_payments IS 'Payment grain fact table tracking payment methods, installments, and split tender amounts per order';

-- 4. fact_reviews
-- GRAIN: One row per customer satisfaction survey submission (review_id, order_id)
CREATE TABLE IF NOT EXISTS warehouse.fact_reviews (
    review_fact_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    review_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NOT NULL,
    
    -- Foreign Keys
    order_fact_key BIGINT NOT NULL REFERENCES warehouse.fact_orders(order_fact_key) ON DELETE CASCADE,
    customer_key BIGINT NOT NULL REFERENCES warehouse.dim_customer(customer_key),
    review_creation_date_key INT NOT NULL REFERENCES warehouse.dim_date(date_key),
    review_answer_date_key INT REFERENCES warehouse.dim_date(date_key),
    
    -- Review Metrics & Sentiment Indicators
    review_score INT NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_response_time_hours NUMERIC(8, 2),       -- review_answer_timestamp - review_creation_date
    has_comment_title BOOLEAN DEFAULT FALSE NOT NULL,
    has_comment_message BOOLEAN DEFAULT FALSE NOT NULL,
    review_comment_title TEXT,
    review_comment_message TEXT,
    
    review_creation_date TIMESTAMP WITH TIME ZONE NOT NULL,
    review_answer_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    
    CONSTRAINT uq_review_order_grain UNIQUE (review_id, order_id)
);
COMMENT ON TABLE warehouse.fact_reviews IS 'Review grain fact table capturing CSAT scores, response latency, and customer sentiment feedback';
