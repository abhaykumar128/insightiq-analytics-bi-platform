-- ==============================================================================
-- Transformation: 09_populate_fact_payments.sql
-- Description: Transforms staging payments into fact_payments
-- Target: warehouse.fact_payments
-- Grain: One row per payment split (order_id, payment_sequential)
-- Idempotent: ON CONFLICT (order_id, payment_sequential) DO UPDATE
-- ==============================================================================

INSERT INTO warehouse.fact_payments (
    order_id,
    payment_sequential,
    order_fact_key,
    customer_key,
    payment_type_key,
    payment_date_key,
    payment_installments,
    payment_value,
    created_at,
    updated_at
)
SELECT 
    sp.order_id,
    sp.payment_sequential,
    fo.order_fact_key,
    fo.customer_key,
    dpt.payment_type_key,
    fo.purchase_date_key AS payment_date_key,
    sp.payment_installments,
    sp.payment_value,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM staging.stg_payments sp
JOIN warehouse.fact_orders fo ON sp.order_id = fo.order_id
JOIN warehouse.dim_payment_type dpt ON LOWER(TRIM(sp.payment_type)) = dpt.payment_type
ON CONFLICT (order_id, payment_sequential) DO UPDATE SET
    payment_installments = EXCLUDED.payment_installments,
    payment_value = EXCLUDED.payment_value,
    payment_type_key = EXCLUDED.payment_type_key,
    updated_at = CURRENT_TIMESTAMP;
