-- ==============================================================================
-- Transformation: 05_populate_dim_seller.sql
-- Description: Transforms merchant staging data into dim_seller with SCD Type 2 logic
-- Target: warehouse.dim_seller
-- Grain: One row per seller_id version
-- ==============================================================================

INSERT INTO warehouse.dim_seller (
    seller_id,
    geography_key,
    seller_zip_code_prefix,
    seller_city,
    seller_state,
    version,
    is_current,
    valid_from,
    valid_to,
    created_at,
    updated_at
)
SELECT 
    ss.seller_id,
    dg.geography_key,
    ss.seller_zip_code_prefix,
    INITCAP(TRIM(ss.seller_city)) AS seller_city,
    UPPER(TRIM(ss.seller_state)) AS seller_state,
    1 AS version,
    TRUE AS is_current,
    CURRENT_TIMESTAMP AS valid_from,
    NULL::TIMESTAMP WITH TIME ZONE AS valid_to,
    CURRENT_TIMESTAMP AS created_at,
    CURRENT_TIMESTAMP AS updated_at
FROM staging.stg_sellers ss
LEFT JOIN warehouse.dim_geography dg ON 
    ss.seller_zip_code_prefix = dg.zip_code_prefix
    AND INITCAP(TRIM(ss.seller_city)) = dg.city
    AND UPPER(TRIM(ss.seller_state)) = dg.state
LEFT JOIN warehouse.dim_seller ds ON ss.seller_id = ds.seller_id AND ds.is_current = TRUE
WHERE ds.seller_key IS NULL;
