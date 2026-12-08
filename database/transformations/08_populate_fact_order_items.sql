-- ==============================================================================
-- Transformation: 08_populate_fact_order_items.sql
-- Description: Transforms staging order items into fact_order_items
-- Target: warehouse.fact_order_items
-- Grain: One row per individual item line (order_id, order_item_id)
-- Idempotent: ON CONFLICT (order_id, order_item_id) DO UPDATE
-- ==============================================================================

INSERT INTO warehouse.fact_order_items (
    order_id,
    order_item_id,
    order_fact_key,
    product_key,
    seller_key,
    customer_key,
    shipping_limit_date_key,
    purchase_date_key,
    shipping_limit_date,
    price,
    freight_value,
    created_at,
    updated_at
)
SELECT 
    soi.order_id,
    soi.order_item_id,
    fo.order_fact_key,
    dp.product_key,
    ds.seller_key,
    fo.customer_key,
    TO_CHAR(soi.shipping_limit_date, 'YYYYMMDD')::INT AS shipping_limit_date_key,
    fo.purchase_date_key,
    soi.shipping_limit_date,
    soi.price,
    soi.freight_value,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM staging.stg_order_items soi
JOIN warehouse.fact_orders fo ON soi.order_id = fo.order_id
JOIN warehouse.dim_product dp ON soi.product_id = dp.product_id AND dp.is_current = TRUE
JOIN warehouse.dim_seller ds ON soi.seller_id = ds.seller_id AND ds.is_current = TRUE
ON CONFLICT (order_id, order_item_id) DO UPDATE SET
    price = EXCLUDED.price,
    freight_value = EXCLUDED.freight_value,
    shipping_limit_date = EXCLUDED.shipping_limit_date,
    shipping_limit_date_key = EXCLUDED.shipping_limit_date_key,
    updated_at = CURRENT_TIMESTAMP;
