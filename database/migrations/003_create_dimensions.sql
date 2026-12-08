-- ==============================================================================
-- Migration: 003_create_dimensions.sql
-- Description: Conformed Dimensions for Olist E-Commerce Data Warehouse
-- Schema: warehouse
-- Includes: dim_date, dim_geography, dim_payment_type, dim_customer, dim_seller, dim_product
-- ==============================================================================

-- 1. dim_date: Role-playing date dimension (YYYYMMDD surrogate integer key)
CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INT PRIMARY KEY,                       -- e.g. 20180101
    full_date DATE NOT NULL UNIQUE,
    year INT NOT NULL,
    quarter INT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month INT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name VARCHAR(15) NOT NULL,
    day INT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week INT NOT NULL CHECK (day_of_week BETWEEN 1 AND 7), -- 1=Monday, 7=Sunday
    day_name VARCHAR(15) NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    week_of_year INT NOT NULL CHECK (week_of_year BETWEEN 1 AND 53),
    fiscal_year INT NOT NULL,
    fiscal_quarter INT NOT NULL CHECK (fiscal_quarter BETWEEN 1 AND 4)
);
COMMENT ON TABLE warehouse.dim_date IS 'Conformed role-playing calendar dimension keyed by YYYYMMDD integers';

-- 2. dim_geography: Standardized zip prefix, city, state, and geographic centroids
CREATE TABLE IF NOT EXISTS warehouse.dim_geography (
    geography_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    zip_code_prefix VARCHAR(10) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(10) NOT NULL,
    latitude NUMERIC(10, 6),
    longitude NUMERIC(10, 6),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT uq_dim_geography_location UNIQUE (zip_code_prefix, city, state)
);
COMMENT ON TABLE warehouse.dim_geography IS 'Geographic dimension storing standardized locations and centroid coordinates';

-- 3. dim_payment_type: Conformed dimension for payment instruments
CREATE TABLE IF NOT EXISTS warehouse.dim_payment_type (
    payment_type_key INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    payment_type VARCHAR(20) NOT NULL UNIQUE,
    payment_type_name VARCHAR(50) NOT NULL,
    is_cash_equivalent BOOLEAN DEFAULT FALSE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE warehouse.dim_payment_type IS 'Payment instrument dimension distinguishing credit card, boleto, voucher, and debit card';

-- Seed initial standard payment types
INSERT INTO warehouse.dim_payment_type (payment_type, payment_type_name, is_cash_equivalent)
VALUES 
    ('credit_card', 'Credit Card', FALSE),
    ('boleto', 'Bank Slip (Boleto)', TRUE),
    ('voucher', 'Voucher / Gift Card', FALSE),
    ('debit_card', 'Debit Card', TRUE),
    ('not_defined', 'Undefined / Other', FALSE)
ON CONFLICT (payment_type) DO NOTHING;

-- 4. dim_customer: Customer dimension (Supports SCD Type 1 & Type 2 tracking)
CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL,               -- Order-specific customer token
    customer_unique_id VARCHAR(32) NOT NULL,        -- Real-world unique customer identifier
    geography_key BIGINT REFERENCES warehouse.dim_geography(geography_key) ON DELETE SET NULL,
    customer_zip_code_prefix VARCHAR(10) NOT NULL,
    customer_city VARCHAR(100) NOT NULL,
    customer_state VARCHAR(10) NOT NULL,
    -- SCD Metadata
    version INT DEFAULT 1 NOT NULL,
    is_current BOOLEAN DEFAULT TRUE NOT NULL,
    valid_from TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    valid_to TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE warehouse.dim_customer IS 'Customer dimension storing both transaction customer_id and persistent customer_unique_id with SCD Type 2 tracking';

-- 5. dim_seller: Merchant / Seller dimension (Supports SCD Type 1 & Type 2 tracking)
CREATE TABLE IF NOT EXISTS warehouse.dim_seller (
    seller_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    seller_id VARCHAR(32) NOT NULL,                 -- Merchant natural ID
    geography_key BIGINT REFERENCES warehouse.dim_geography(geography_key) ON DELETE SET NULL,
    seller_zip_code_prefix VARCHAR(10) NOT NULL,
    seller_city VARCHAR(100) NOT NULL,
    seller_state VARCHAR(10) NOT NULL,
    -- SCD Metadata
    version INT DEFAULT 1 NOT NULL,
    is_current BOOLEAN DEFAULT TRUE NOT NULL,
    valid_from TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    valid_to TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE warehouse.dim_seller IS 'Seller dimension tracking merchant locations and lifecycle';

-- 6. dim_product: Product catalog dimension with translated categories
CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id VARCHAR(32) NOT NULL,                 -- Catalog SKU natural ID
    product_category_name VARCHAR(100),              -- Portuguese category name
    product_category_name_english VARCHAR(100),      -- English translated category name
    product_name_length INT,
    product_description_length INT,
    product_photos_qty INT,
    product_weight_g NUMERIC(10, 2),
    product_length_cm NUMERIC(10, 2),
    product_height_cm NUMERIC(10, 2),
    product_width_cm NUMERIC(10, 2),
    -- SCD Metadata
    version INT DEFAULT 1 NOT NULL,
    is_current BOOLEAN DEFAULT TRUE NOT NULL,
    valid_from TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    valid_to TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE warehouse.dim_product IS 'Product dimension with standardized physical dimensions and English category translation';
