-- ==============================================================================
-- Transformation: 03_populate_dim_payment_type.sql
-- Description: Populates conformed payment instruments from staging
-- Target: warehouse.dim_payment_type
-- Grain: One row per distinct payment_type code
-- Idempotent: ON CONFLICT (payment_type) DO NOTHING
-- ==============================================================================

INSERT INTO warehouse.dim_payment_type (
    payment_type,
    payment_type_name,
    is_cash_equivalent,
    created_at
)
SELECT DISTINCT
    LOWER(TRIM(payment_type)) AS payment_type,
    CASE 
        WHEN LOWER(TRIM(payment_type)) = 'credit_card' THEN 'Credit Card'
        WHEN LOWER(TRIM(payment_type)) = 'boleto' THEN 'Bank Slip (Boleto)'
        WHEN LOWER(TRIM(payment_type)) = 'voucher' THEN 'Voucher / Gift Card'
        WHEN LOWER(TRIM(payment_type)) = 'debit_card' THEN 'Debit Card'
        ELSE 'Other / Undefined'
    END AS payment_type_name,
    CASE 
        WHEN LOWER(TRIM(payment_type)) IN ('boleto', 'debit_card') THEN TRUE 
        ELSE FALSE 
    END AS is_cash_equivalent,
    CURRENT_TIMESTAMP
FROM staging.stg_payments
WHERE payment_type IS NOT NULL AND TRIM(payment_type) != ''
ON CONFLICT (payment_type) DO NOTHING;
