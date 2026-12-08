-- ==============================================================================
-- Transformation: 04_populate_dim_customer.sql
-- Description: Transforms customer staging data into dim_customer with SCD Type 2 logic
-- Target: warehouse.dim_customer
-- Grain: One row per customer_id version
-- ==============================================================================

-- Step A: Insert new customer records not yet present in dim_customer
INSERT INTO warehouse.dim_customer (
    customer_id,
    customer_unique_id,
    geography_key,
    customer_zip_code_prefix,
    customer_city,
    customer_state,
    version,
    is_current,
    valid_from,
    valid_to,
    created_at,
    updated_at
)
SELECT 
    sc.customer_id,
    sc.customer_unique_id,
    dg.geography_key,
    sc.customer_zip_code_prefix,
    INITCAP(TRIM(sc.customer_city)) AS customer_city,
    UPPER(TRIM(sc.customer_state)) AS customer_state,
    1 AS version,
    TRUE AS is_current,
    CURRENT_TIMESTAMP AS valid_from,
    NULL::TIMESTAMP WITH TIME ZONE AS valid_to,
    CURRENT_TIMESTAMP AS created_at,
    CURRENT_TIMESTAMP AS updated_at
FROM staging.stg_customers sc
LEFT JOIN warehouse.dim_geography dg ON 
    sc.customer_zip_code_prefix = dg.zip_code_prefix
    AND INITCAP(TRIM(sc.customer_city)) = dg.city
    AND UPPER(TRIM(sc.customer_state)) = dg.state
LEFT JOIN warehouse.dim_customer dc ON sc.customer_id = dc.customer_id AND dc.is_current = TRUE
WHERE dc.customer_key IS NULL;
