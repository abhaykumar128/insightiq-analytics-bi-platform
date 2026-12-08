-- ==============================================================================
-- Master Initialization Script: init_db.sql
-- Description: Executes all schema migrations sequentially in safe idempotent order
-- Database: analytics_warehouse
-- ==============================================================================

BEGIN;

-- 1. Create Logical Schemas
\i migrations/001_create_schemas.sql

-- 2. Create Staging Tables
\i migrations/002_create_staging_tables.sql

-- 3. Create Conformed Dimensions
\i migrations/003_create_dimensions.sql

-- 4. Create Fact Tables
\i migrations/004_create_facts.sql

-- 5. Create Performance Indexes
\i migrations/005_create_indexes.sql

-- 6. Create Pipeline Monitoring & Observability Tables
\i migrations/006_create_monitoring_tables.sql

-- 7. Create Analytics Views
\i migrations/007_create_analytics_views.sql

COMMIT;
