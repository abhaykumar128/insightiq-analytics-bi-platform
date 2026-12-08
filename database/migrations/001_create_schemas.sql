-- ==============================================================================
-- Migration: 001_create_schemas.sql
-- Description: Create logical schemas for Analytics Engineering Platform
-- Database: analytics_warehouse
-- Schemas: raw, staging, warehouse, analytics, monitoring
-- ==============================================================================

-- 1. Raw Schema: Dedicated for landing untransformed source tables or external tables
CREATE SCHEMA IF NOT EXISTS raw;
COMMENT ON SCHEMA raw IS 'Landing schema for untransformed source tables, raw file dumps, and external tables';

-- 2. Staging Schema: Cleaned, type-casted, deduplicated mirror of raw source data
CREATE SCHEMA IF NOT EXISTS staging;
COMMENT ON SCHEMA staging IS 'Staging layer where raw source data is standardized, typed, and staged before warehouse loading';

-- 3. Warehouse Schema: Enterprise dimensional model (Star Schema: Dimensions and Facts)
CREATE SCHEMA IF NOT EXISTS warehouse;
COMMENT ON SCHEMA warehouse IS 'Core dimensional data warehouse layer containing conformed dimensions and granular fact tables';

-- 4. Analytics Schema: High-performance business views, reporting aggregations, and marts
CREATE SCHEMA IF NOT EXISTS analytics;
COMMENT ON SCHEMA analytics IS 'Semantic reporting layer containing pre-computed metrics, business views, and analytical marts';

-- 5. Monitoring Schema: Pipeline orchestration observability, quality check results, audit logs
CREATE SCHEMA IF NOT EXISTS monitoring;
COMMENT ON SCHEMA monitoring IS 'Observability schema tracking ETL runs, logs, data quality assertion results, and rejected records';
