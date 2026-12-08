-- ==============================================================================
-- Transformation: 06_populate_dim_product.sql
-- Description: Transforms product catalog and translates Portuguese categories to English
-- Target: warehouse.dim_product
-- Grain: One row per catalog product SKU (product_id)
-- ==============================================================================

INSERT INTO warehouse.dim_product (
    product_id,
    product_category_name,
    product_category_name_english,
    product_name_length,
    product_description_length,
    product_photos_qty,
    product_weight_g,
    product_length_cm,
    product_height_cm,
    product_width_cm,
    version,
    is_current,
    valid_from,
    valid_to,
    created_at,
    updated_at
)
SELECT 
    sp.product_id,
    sp.product_category_name,
    COALESCE(sct.product_category_name_english, sp.product_category_name, 'Unknown') AS product_category_name_english,
    sp.product_name_length,
    sp.product_description_length,
    sp.product_photos_qty,
    sp.product_weight_g,
    sp.product_length_cm,
    sp.product_height_cm,
    sp.product_width_cm,
    1 AS version,
    TRUE AS is_current,
    CURRENT_TIMESTAMP AS valid_from,
    NULL::TIMESTAMP WITH TIME ZONE AS valid_to,
    CURRENT_TIMESTAMP AS created_at,
    CURRENT_TIMESTAMP AS updated_at
FROM staging.stg_products sp
LEFT JOIN staging.stg_category_translation sct ON sp.product_category_name = sct.product_category_name
LEFT JOIN warehouse.dim_product dp ON sp.product_id = dp.product_id AND dp.is_current = TRUE
WHERE dp.product_key IS NULL;
