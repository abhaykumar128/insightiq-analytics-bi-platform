-- ==============================================================================
-- Transformation: 02_populate_dim_geography.sql
-- Description: Aggregates centroid coordinates by postal prefix, city, and state
-- Target: warehouse.dim_geography
-- Grain: One row per unique (zip_code_prefix, city, state)
-- Idempotent: ON CONFLICT (zip_code_prefix, city, state) DO UPDATE
-- ==============================================================================

WITH geo_centroids AS (
    SELECT 
        geolocation_zip_code_prefix AS zip_code_prefix,
        INITCAP(TRIM(geolocation_city)) AS city,
        UPPER(TRIM(geolocation_state)) AS state,
        ROUND(AVG(geolocation_lat)::NUMERIC, 6) AS latitude,
        ROUND(AVG(geolocation_lng)::NUMERIC, 6) AS longitude
    FROM staging.stg_geolocation
    WHERE geolocation_zip_code_prefix IS NOT NULL
      AND geolocation_city IS NOT NULL
      AND geolocation_state IS NOT NULL
    GROUP BY 
        geolocation_zip_code_prefix,
        INITCAP(TRIM(geolocation_city)),
        UPPER(TRIM(geolocation_state))
),
combined_sources AS (
    -- Include any zip codes found in customers or sellers that might be missing in geolocation dataset
    SELECT zip_code_prefix, city, state, latitude, longitude FROM geo_centroids
    UNION
    SELECT 
        customer_zip_code_prefix AS zip_code_prefix,
        INITCAP(TRIM(customer_city)) AS city,
        UPPER(TRIM(customer_state)) AS state,
        NULL::NUMERIC AS latitude,
        NULL::NUMERIC AS longitude
    FROM staging.stg_customers
    UNION
    SELECT 
        seller_zip_code_prefix AS zip_code_prefix,
        INITCAP(TRIM(seller_city)) AS city,
        UPPER(TRIM(seller_state)) AS state,
        NULL::NUMERIC AS latitude,
        NULL::NUMERIC AS longitude
    FROM staging.stg_sellers
)
INSERT INTO warehouse.dim_geography (
    zip_code_prefix,
    city,
    state,
    latitude,
    longitude,
    created_at,
    updated_at
)
SELECT 
    zip_code_prefix,
    city,
    state,
    MAX(latitude) AS latitude,
    MAX(longitude) AS longitude,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM combined_sources
GROUP BY zip_code_prefix, city, state
ON CONFLICT (zip_code_prefix, city, state) DO UPDATE SET
    latitude = COALESCE(EXCLUDED.latitude, warehouse.dim_geography.latitude),
    longitude = COALESCE(EXCLUDED.longitude, warehouse.dim_geography.longitude),
    updated_at = CURRENT_TIMESTAMP;
