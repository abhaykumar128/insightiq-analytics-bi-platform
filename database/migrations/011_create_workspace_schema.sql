-- ==============================================================================
-- Migration: 011_create_workspace_schema.sql
-- Description: Persistent Workspaces, Multi-Format Dataset Registry, Discovery,
--              Analytics Roadmaps, Onboarding Progress, Saved Assets, Activity Log
-- Schema: workspace
-- ==============================================================================

CREATE SCHEMA IF NOT EXISTS workspace;
COMMENT ON SCHEMA workspace IS 'Persistent user workspaces, durable uploaded dataset metadata, AI discovery reports, roadmaps, and saved analyses';

-- 1. workspace.workspaces
CREATE TABLE IF NOT EXISTS workspace.workspaces (
    workspace_id VARCHAR(64) PRIMARY KEY,
    owner_id VARCHAR(64) NOT NULL,
    name VARCHAR(160) NOT NULL DEFAULT 'Default Workspace',
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_workspace_owner
    ON workspace.workspaces (owner_id);

-- 2. workspace.datasets (Authoritative persistent dataset registry)
CREATE TABLE IF NOT EXISTS workspace.datasets (
    dataset_id VARCHAR(64) PRIMARY KEY,
    workspace_id VARCHAR(64) NOT NULL REFERENCES workspace.workspaces(workspace_id) ON DELETE CASCADE,
    owner_id VARCHAR(64) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_file_ref VARCHAR(512) NOT NULL,
    file_format VARCHAR(24) NOT NULL,               -- CSV, XLSX, XLS, JSON, PARQUET, PDF, DOCX, TXT
    file_classification VARCHAR(40) NOT NULL,       -- structured_tabular, semi_structured, unstructured_text, mixed_document, unsupported
    file_size_bytes BIGINT NOT NULL,
    checksum_sha256 VARCHAR(64) NOT NULL,
    dataset_name VARCHAR(255) NOT NULL,
    dataset_description TEXT DEFAULT '',
    row_count INT NOT NULL DEFAULT 0,
    column_count INT NOT NULL DEFAULT 0,
    sheet_names JSONB NOT NULL DEFAULT '[]'::jsonb,
    selected_sheet VARCHAR(120),
    detected_domain VARCHAR(60) NOT NULL DEFAULT 'unknown',
    domain_confidence NUMERIC(5, 4) NOT NULL DEFAULT 0.0,
    processing_status VARCHAR(32) NOT NULL DEFAULT 'uploaded'
        CHECK (processing_status IN ('uploaded', 'queued', 'profiling', 'cleaning', 'validating', 'processing', 'ready', 'failed', 'archived')),
    data_quality_score NUMERIC(5, 2),
    dataset_version INT NOT NULL DEFAULT 1,
    parent_dataset_id VARCHAR(64) REFERENCES workspace.datasets(dataset_id) ON DELETE SET NULL,
    processing_errors JSONB NOT NULL DEFAULT '[]'::jsonb,
    related_pipeline_run_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    ai_analysis_status VARCHAR(32) NOT NULL DEFAULT 'pending', -- pending | completed | failed
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,
    is_sample BOOLEAN NOT NULL DEFAULT FALSE,
    upload_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    last_accessed_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ws_datasets_owner_ws
    ON workspace.datasets (workspace_id, owner_id, is_archived, upload_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_ws_datasets_checksum
    ON workspace.datasets (workspace_id, checksum_sha256);

-- 3. workspace.dataset_history
CREATE TABLE IF NOT EXISTS workspace.dataset_history (
    history_id VARCHAR(64) PRIMARY KEY,
    dataset_id VARCHAR(64) NOT NULL REFERENCES workspace.datasets(dataset_id) ON DELETE CASCADE,
    event_type VARCHAR(60) NOT NULL,
    status VARCHAR(32) NOT NULL,
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 4. workspace.dataset_discovery (Profiles, capabilities, use cases, chart & ML advice)
CREATE TABLE IF NOT EXISTS workspace.dataset_discovery (
    dataset_id VARCHAR(64) PRIMARY KEY REFERENCES workspace.datasets(dataset_id) ON DELETE CASCADE,
    profile_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    semantic_columns_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    domain_analysis_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    capabilities_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    use_cases_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    chart_recommendations_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    ml_recommendations_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_questions_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    document_analysis_json JSONB,
    ai_summary_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 5. workspace.analytics_roadmaps & roadmap_steps
CREATE TABLE IF NOT EXISTS workspace.analytics_roadmaps (
    roadmap_id VARCHAR(64) PRIMARY KEY,
    dataset_id VARCHAR(64) NOT NULL UNIQUE REFERENCES workspace.datasets(dataset_id) ON DELETE CASCADE,
    workspace_id VARCHAR(64) NOT NULL,
    steps_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    current_step_number INT NOT NULL DEFAULT 1,
    completion_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.0,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 6. workspace.user_preferences & onboarding_progress
CREATE TABLE IF NOT EXISTS workspace.user_preferences (
    user_id VARCHAR(64) PRIMARY KEY,
    workspace_id VARCHAR(64) NOT NULL,
    experience_level VARCHAR(40) NOT NULL DEFAULT 'beginner', -- beginner | analyst | data_scientist | business | advanced
    last_active_dataset_id VARCHAR(64),
    external_ai_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    preferences_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS workspace.onboarding_progress (
    user_id VARCHAR(64) PRIMARY KEY,
    welcome_completed BOOLEAN NOT NULL DEFAULT FALSE,
    sidebar_tour_completed BOOLEAN NOT NULL DEFAULT FALSE,
    completed_page_tours JSONB NOT NULL DEFAULT '[]'::jsonb,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 7. workspace.saved_analyses & saved_charts
CREATE TABLE IF NOT EXISTS workspace.saved_analyses (
    analysis_id VARCHAR(64) PRIMARY KEY,
    workspace_id VARCHAR(64) NOT NULL,
    owner_id VARCHAR(64) NOT NULL,
    dataset_id VARCHAR(64) REFERENCES workspace.datasets(dataset_id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    analysis_type VARCHAR(60) NOT NULL,
    payload_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS workspace.saved_charts (
    chart_id VARCHAR(64) PRIMARY KEY,
    workspace_id VARCHAR(64) NOT NULL,
    owner_id VARCHAR(64) NOT NULL,
    dataset_id VARCHAR(64) REFERENCES workspace.datasets(dataset_id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    chart_spec_json JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 8. workspace.activity_history
CREATE TABLE IF NOT EXISTS workspace.activity_history (
    activity_id VARCHAR(64) PRIMARY KEY,
    workspace_id VARCHAR(64) NOT NULL,
    owner_id VARCHAR(64) NOT NULL,
    dataset_id VARCHAR(64),
    event_type VARCHAR(60) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ws_activity_owner_created
    ON workspace.activity_history (workspace_id, owner_id, created_at DESC);
