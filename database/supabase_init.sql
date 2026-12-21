-- ==============================================================================
-- Supabase Init Script — InsightIQ Analytics Platform
-- Paste this entire file into Supabase → SQL Editor → Run
-- This creates all schemas, tables, indexes, and views in one shot
-- ==============================================================================

-- Load all migrations in order
-- (Supabase uses PostgreSQL 15+ so all syntax is compatible)

\i migrations/001_create_schemas.sql
\i migrations/002_create_staging_tables.sql
\i migrations/003_create_dimensions.sql
\i migrations/004_create_facts.sql
\i migrations/005_create_indexes.sql
\i migrations/006_create_monitoring_tables.sql
\i migrations/007_create_analytics_views.sql
\i migrations/008_create_ml_schema.sql
\i migrations/009_create_ml_powerbi_views.sql
\i migrations/010_create_ai_schema.sql
\i migrations/011_create_workspace_schema.sql
