-- ==============================================================================
-- Supabase Production Deployment Script — InsightIQ Analytics Platform
-- 
-- HOW TO USE:
--   1. Go to your Supabase project → SQL Editor
--   2. Copy-paste each migration file content IN ORDER (001 → 011)
--   3. Run each one separately, or use the combined script below
--
-- NOTE: Supabase SQL Editor does NOT support \i (psql meta-commands).
--       You must paste each migration file's SQL content directly.
--       The order below is mandatory — later migrations depend on earlier ones.
-- ==============================================================================

-- ============================================================
-- STEP 1: Run migrations/001_create_schemas.sql
-- ============================================================
CREATE SCHEMA IF NOT EXISTS raw;
COMMENT ON SCHEMA raw IS 'Landing schema for untransformed source tables';

CREATE SCHEMA IF NOT EXISTS staging;
COMMENT ON SCHEMA staging IS 'Staging layer for standardized source data';

CREATE SCHEMA IF NOT EXISTS warehouse;
COMMENT ON SCHEMA warehouse IS 'Core dimensional data warehouse layer';

CREATE SCHEMA IF NOT EXISTS analytics;
COMMENT ON SCHEMA analytics IS 'Semantic reporting layer with pre-computed metrics';

CREATE SCHEMA IF NOT EXISTS monitoring;
COMMENT ON SCHEMA monitoring IS 'Observability schema for ETL runs and data quality';

-- ============================================================
-- After running this, continue with migrations 002 through 011
-- by pasting each file's content in the SQL Editor and running.
-- ============================================================
