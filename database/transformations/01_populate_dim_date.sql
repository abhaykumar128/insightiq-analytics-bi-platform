-- ==============================================================================
-- Transformation: 01_populate_dim_date.sql
-- Description: Generates calendar dates from 2016-01-01 through 2026-12-31
-- Target: warehouse.dim_date
-- Grain: One row per calendar day
-- Idempotent: ON CONFLICT (date_key) DO NOTHING
-- ==============================================================================

INSERT INTO warehouse.dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month,
    month_name,
    day,
    day_of_week,
    day_name,
    is_weekend,
    week_of_year,
    fiscal_year,
    fiscal_quarter
)
SELECT 
    TO_CHAR(datum, 'YYYYMMDD')::INT AS date_key,
    datum AS full_date,
    EXTRACT(YEAR FROM datum)::INT AS year,
    EXTRACT(QUARTER FROM datum)::INT AS quarter,
    EXTRACT(MONTH FROM datum)::INT AS month,
    TO_CHAR(datum, 'Month') AS month_name,
    EXTRACT(DAY FROM datum)::INT AS day,
    EXTRACT(ISODOW FROM datum)::INT AS day_of_week, -- 1=Monday, 7=Sunday
    TO_CHAR(datum, 'Day') AS day_name,
    CASE WHEN EXTRACT(ISODOW FROM datum) IN (6, 7) THEN TRUE ELSE FALSE END AS is_weekend,
    EXTRACT(WEEK FROM datum)::INT AS week_of_year,
    EXTRACT(YEAR FROM datum)::INT AS fiscal_year,
    EXTRACT(QUARTER FROM datum)::INT AS fiscal_quarter
FROM GENERATE_SERIES('2016-01-01'::DATE, '2026-12-31'::DATE, '1 day'::INTERVAL) AS datum
ON CONFLICT (date_key) DO NOTHING;
