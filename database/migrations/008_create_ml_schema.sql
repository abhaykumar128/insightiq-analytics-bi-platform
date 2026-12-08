-- ==============================================================================
-- Migration: 008_create_ml_schema.sql
-- Description: Machine Learning, Forecasting, Anomaly Detection, and MLOps Schema
-- Schema: ml
-- Preserves all existing raw, staging, warehouse, analytics, and monitoring schemas.
-- ==============================================================================

CREATE SCHEMA IF NOT EXISTS ml;
COMMENT ON SCHEMA ml IS 'Machine Learning Operations, forecasting outputs, anomaly detection, explainability, and drift monitoring';

-- 1. ml.model_registry
CREATE TABLE IF NOT EXISTS ml.model_registry (
    model_id VARCHAR(64) PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_type VARCHAR(50) NOT NULL,              -- e.g. 'statistical_baseline', 'xgboost', 'lstm', 'isolation_forest', 'autoencoder'
    task_type VARCHAR(40) NOT NULL,               -- 'forecasting' | 'anomaly_detection'
    target_metric VARCHAR(60) NOT NULL,           -- e.g. 'daily_revenue', 'daily_orders', 'multivariate_kpi'
    model_version VARCHAR(32) NOT NULL,
    dataset_fingerprint VARCHAR(64) NOT NULL,
    artifact_path VARCHAR(512) NOT NULL,          -- Filesystem / object storage path; never stores raw binary blobs
    hyperparameters JSONB NOT NULL DEFAULT '{}'::jsonb,
    feature_columns JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    status VARCHAR(30) NOT NULL DEFAULT 'registered', -- 'registered' | 'active' | 'archived' | 'rolled_back'
    promoted_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT uq_model_name_version UNIQUE (model_name, model_version)
);

CREATE INDEX IF NOT EXISTS idx_ml_model_registry_active
    ON ml.model_registry (task_type, target_metric, is_active);

-- 2. ml.training_runs
CREATE TABLE IF NOT EXISTS ml.training_runs (
    run_id VARCHAR(64) PRIMARY KEY,
    job_id VARCHAR(64) NOT NULL UNIQUE,
    model_id VARCHAR(64) REFERENCES ml.model_registry(model_id) ON DELETE SET NULL,
    task_type VARCHAR(40) NOT NULL,
    target_metric VARCHAR(60) NOT NULL,
    dataset_version VARCHAR(64) NOT NULL,
    dataset_fingerprint VARCHAR(64) NOT NULL,
    trigger_source VARCHAR(30) NOT NULL DEFAULT 'manual', -- 'manual' | 'etl_hook' | 'scheduled'
    status VARCHAR(30) NOT NULL DEFAULT 'queued',         -- 'queued' | 'running' | 'completed' | 'failed' | 'skipped'
    progress_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    current_stage VARCHAR(80),
    training_params JSONB NOT NULL DEFAULT '{}'::jsonb,
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_ml_training_runs_status
    ON ml.training_runs (status, started_at DESC);

-- 3. ml.model_metrics
CREATE TABLE IF NOT EXISTS ml.model_metrics (
    metric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id VARCHAR(64) NOT NULL REFERENCES ml.training_runs(run_id) ON DELETE CASCADE,
    model_id VARCHAR(64) NOT NULL REFERENCES ml.model_registry(model_id) ON DELETE CASCADE,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(32) NOT NULL,
    dataset_version VARCHAR(64) NOT NULL,
    forecast_horizon INT,                         -- e.g. 7, 14, 30, 90 days (NULL for anomaly models)
    split_type VARCHAR(20) NOT NULL,              -- 'validation' | 'test' | 'backtest'
    mae NUMERIC(14, 4),
    rmse NUMERIC(14, 4),
    wape NUMERIC(10, 4),
    mape NUMERIC(10, 4),
    extra_metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
    evaluated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ml_model_metrics_model
    ON ml.model_metrics (model_id, split_type);

-- 4. ml.forecasts
CREATE TABLE IF NOT EXISTS ml.forecasts (
    forecast_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    prediction_id VARCHAR(64) NOT NULL UNIQUE,
    model_id VARCHAR(64) NOT NULL REFERENCES ml.model_registry(model_id) ON DELETE CASCADE,
    run_id VARCHAR(64) REFERENCES ml.training_runs(run_id) ON DELETE SET NULL,
    forecast_date DATE NOT NULL,
    horizon_days INT NOT NULL CHECK (horizon_days IN (7, 14, 30, 90)),
    target_metric VARCHAR(60) NOT NULL,           -- 'revenue' | 'orders' | 'category_demand' | 'regional_sales' | 'product_demand'
    dimension_type VARCHAR(30) NOT NULL DEFAULT 'global', -- 'global' | 'category' | 'region' | 'product'
    dimension_value VARCHAR(120) NOT NULL DEFAULT 'ALL',
    predicted_value NUMERIC(14, 2) NOT NULL,
    lower_bound NUMERIC(14, 2) NOT NULL,
    upper_bound NUMERIC(14, 2) NOT NULL,
    confidence_level NUMERIC(4, 2) NOT NULL DEFAULT 0.90,
    shap_summary JSONB DEFAULT '{}'::jsonb,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ml_forecasts_lookup
    ON ml.forecasts (target_metric, dimension_type, dimension_value, horizon_days, forecast_date);

-- 5. ml.anomalies
CREATE TABLE IF NOT EXISTS ml.anomalies (
    anomaly_id VARCHAR(64) PRIMARY KEY,
    model_id VARCHAR(64) REFERENCES ml.model_registry(model_id) ON DELETE SET NULL,
    detection_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    metric_date DATE NOT NULL,
    affected_metric VARCHAR(80) NOT NULL,
    observed_value NUMERIC(14, 4) NOT NULL,
    expected_min NUMERIC(14, 4) NOT NULL,
    expected_max NUMERIC(14, 4) NOT NULL,
    percentage_deviation NUMERIC(10, 4) NOT NULL,
    anomaly_score NUMERIC(10, 6) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    affected_category VARCHAR(120),
    affected_seller VARCHAR(64),
    affected_region VARCHAR(30),
    detection_method VARCHAR(50) NOT NULL,        -- 'rolling_zscore' | 'isolation_forest' | 'autoencoder'
    supporting_evidence JSONB NOT NULL DEFAULT '{}'::jsonb,
    investigation_status VARCHAR(30) NOT NULL DEFAULT 'pending' -- 'pending' | 'investigated' | 'acknowledged' | 'resolved'
);

CREATE INDEX IF NOT EXISTS idx_ml_anomalies_severity_date
    ON ml.anomalies (severity, metric_date DESC);

-- 6. ml.anomaly_investigations
CREATE TABLE IF NOT EXISTS ml.anomaly_investigations (
    investigation_id VARCHAR(64) PRIMARY KEY,
    anomaly_id VARCHAR(64) NOT NULL REFERENCES ml.anomalies(anomaly_id) ON DELETE CASCADE,
    summary TEXT NOT NULL,
    contributing_factors JSONB NOT NULL DEFAULT '[]'::jsonb,
    dimension_breakdowns JSONB NOT NULL DEFAULT '{}'::jsonb,
    data_completeness_check JSONB NOT NULL DEFAULT '{}'::jsonb,
    recommended_actions JSONB NOT NULL DEFAULT '[]'::jsonb,
    causal_disclaimer TEXT NOT NULL DEFAULT 'Factors reflect statistical association and metric decomposition, not confirmed causal proof.',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ml_anomaly_investigations_anomaly
    ON ml.anomaly_investigations (anomaly_id);

-- 7. ml.prediction_history
CREATE TABLE IF NOT EXISTS ml.prediction_history (
    history_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    prediction_id VARCHAR(64) NOT NULL,
    model_id VARCHAR(64) NOT NULL REFERENCES ml.model_registry(model_id) ON DELETE CASCADE,
    target_metric VARCHAR(60) NOT NULL,
    target_date DATE NOT NULL,
    predicted_value NUMERIC(14, 4) NOT NULL,
    actual_value NUMERIC(14, 4),
    absolute_error NUMERIC(14, 4),
    feature_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    shap_explanation JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ml_prediction_history_pred_id
    ON ml.prediction_history (prediction_id);

-- 8. ml.drift_reports
CREATE TABLE IF NOT EXISTS ml.drift_reports (
    drift_id VARCHAR(64) PRIMARY KEY,
    model_id VARCHAR(64) REFERENCES ml.model_registry(model_id) ON DELETE SET NULL,
    reference_dataset_fingerprint VARCHAR(64) NOT NULL,
    current_dataset_fingerprint VARCHAR(64) NOT NULL,
    overall_drift_detected BOOLEAN NOT NULL DEFAULT FALSE,
    drift_score NUMERIC(10, 6) NOT NULL,
    feature_drift_details JSONB NOT NULL DEFAULT '{}'::jsonb,
    evaluated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ml_drift_reports_eval
    ON ml.drift_reports (evaluated_at DESC);
