-- ==============================================================================
-- Migration: 006_create_monitoring_tables.sql
-- Description: Monitoring & Data Observability Tables
-- Schema: monitoring
-- Includes: pipeline_runs, pipeline_logs, data_quality_results, rejected_records, dataset_registry
-- ==============================================================================

-- 1. dataset_registry: Catalog of known data sources, schemas, and ingestion states
CREATE TABLE IF NOT EXISTS monitoring.dataset_registry (
    dataset_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dataset_name VARCHAR(100) NOT NULL UNIQUE,
    source_path VARCHAR(255) NOT NULL,
    file_format VARCHAR(20) DEFAULT 'csv' NOT NULL,
    expected_columns JSONB NOT NULL,
    last_checksum VARCHAR(64),
    last_ingested_at TIMESTAMP WITH TIME ZONE,
    total_records_ingested BIGINT DEFAULT 0 NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
COMMENT ON TABLE monitoring.dataset_registry IS 'Catalog of registered datasets with metadata, column contracts, and ingestion history';

-- 2. pipeline_runs: High-level execution records for ETL pipelines
CREATE TABLE IF NOT EXISTS monitoring.pipeline_runs (
    run_id UUID PRIMARY KEY,
    pipeline_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('PENDING', 'RUNNING', 'SUCCESS', 'FAILED', 'PARTIAL_SUCCESS')),
    start_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE,
    duration_seconds NUMERIC(10, 2),
    records_extracted INT DEFAULT 0 NOT NULL,
    records_loaded INT DEFAULT 0 NOT NULL,
    records_rejected INT DEFAULT 0 NOT NULL,
    error_message TEXT,
    execution_metadata JSONB,
    triggered_by VARCHAR(50) DEFAULT 'system' NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_status ON monitoring.pipeline_runs(status);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_start_time ON monitoring.pipeline_runs(start_time DESC);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_name ON monitoring.pipeline_runs(pipeline_name);
COMMENT ON TABLE monitoring.pipeline_runs IS 'Tracks batch pipeline execution runs, execution duration, and throughput metrics';

-- 3. pipeline_logs: Granular step-by-step audit logging for pipeline runs
CREATE TABLE IF NOT EXISTS monitoring.pipeline_logs (
    log_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID REFERENCES monitoring.pipeline_runs(run_id) ON DELETE CASCADE,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    log_level VARCHAR(10) NOT NULL CHECK (log_level IN ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')),
    component VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    details JSONB
);
CREATE INDEX IF NOT EXISTS idx_pipeline_logs_run_id ON monitoring.pipeline_logs(run_id);
CREATE INDEX IF NOT EXISTS idx_pipeline_logs_level ON monitoring.pipeline_logs(log_level);
CREATE INDEX IF NOT EXISTS idx_pipeline_logs_timestamp ON monitoring.pipeline_logs(timestamp DESC);
COMMENT ON TABLE monitoring.pipeline_logs IS 'Granular execution logs emitted during pipeline stages';

-- 4. data_quality_results: Test assertions and data contract validation outcomes
CREATE TABLE IF NOT EXISTS monitoring.data_quality_results (
    check_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID REFERENCES monitoring.pipeline_runs(run_id) ON DELETE SET NULL,
    target_schema VARCHAR(50) NOT NULL,
    target_table VARCHAR(100) NOT NULL,
    target_column VARCHAR(100),
    check_name VARCHAR(100) NOT NULL,
    check_type VARCHAR(50) NOT NULL CHECK (check_type IN ('NULL_CHECK', 'UNIQUE_CHECK', 'REFERENTIAL_INTEGRITY', 'RANGE_CHECK', 'SCHEMA_DRIFT', 'BUSINESS_RULE')),
    status VARCHAR(20) NOT NULL CHECK (status IN ('PASSED', 'WARNING', 'FAILED')),
    expected_value TEXT,
    actual_value TEXT,
    failed_records_count INT DEFAULT 0 NOT NULL,
    execution_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    details JSONB
);
CREATE INDEX IF NOT EXISTS idx_data_quality_table ON monitoring.data_quality_results(target_table);
CREATE INDEX IF NOT EXISTS idx_data_quality_status ON monitoring.data_quality_results(status);
CREATE INDEX IF NOT EXISTS idx_data_quality_run_id ON monitoring.data_quality_results(run_id);
COMMENT ON TABLE monitoring.data_quality_results IS 'Outcomes of data quality assertion rules run against staging and warehouse tables';

-- 5. rejected_records: Quarantine table for records failing schema/quality constraints
CREATE TABLE IF NOT EXISTS monitoring.rejected_records (
    rejection_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id UUID REFERENCES monitoring.pipeline_runs(run_id) ON DELETE SET NULL,
    source_table VARCHAR(100) NOT NULL,
    rejection_reason VARCHAR(255) NOT NULL,
    raw_record JSONB NOT NULL,
    rejected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rejected_records_table ON monitoring.rejected_records(source_table);
CREATE INDEX IF NOT EXISTS idx_rejected_records_reason ON monitoring.rejected_records(rejection_reason);
CREATE INDEX IF NOT EXISTS idx_rejected_records_time ON monitoring.rejected_records(rejected_at DESC);
COMMENT ON TABLE monitoring.rejected_records IS 'Quarantine storage for erroneous records rejected during ETL validation';
