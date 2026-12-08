-- ==============================================================================
-- Migration: 010_create_ai_schema.sql
-- Description: Agentic AI Copilot, Conversations, Insights, Reports, Guardrail Audit Schema
-- Schema: ai
-- Preserves all existing schemas (raw, staging, warehouse, analytics, monitoring, ml).
-- ==============================================================================

CREATE SCHEMA IF NOT EXISTS ai;
COMMENT ON SCHEMA ai IS 'Agentic AI Copilot conversations, tool audit trails, generated insights, recommendations, and reports';

-- 1. ai.conversations (User-isolated session management + retention controls)
CREATE TABLE IF NOT EXISTS ai.conversations (
    conversation_id VARCHAR(64) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL DEFAULT 'default_analyst',
    user_role VARCHAR(32) NOT NULL DEFAULT 'analyst',
    title VARCHAR(255) NOT NULL DEFAULT 'New Business Analysis',
    summary TEXT,
    active_context JSONB NOT NULL DEFAULT '{}'::jsonb, -- Active date filters, metrics, entities
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP + INTERVAL '90 days') NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_conversations_user_updated
    ON ai.conversations (user_id, is_deleted, updated_at DESC);

-- 2. ai.messages
CREATE TABLE IF NOT EXISTS ai.messages (
    message_id VARCHAR(64) PRIMARY KEY,
    conversation_id VARCHAR(64) NOT NULL REFERENCES ai.conversations(conversation_id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    structured_response JSONB,                    -- Full validated AI response contract
    execution_steps JSONB NOT NULL DEFAULT '[]'::jsonb, -- User-facing summaries only (no hidden CoT)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_messages_conv_created
    ON ai.messages (conversation_id, created_at ASC);

-- 3. ai.agent_runs (Bounded multi-agent workflow tracking)
CREATE TABLE IF NOT EXISTS ai.agent_runs (
    run_id VARCHAR(64) PRIMARY KEY,
    conversation_id VARCHAR(64) REFERENCES ai.conversations(conversation_id) ON DELETE SET NULL,
    user_id VARCHAR(64) NOT NULL,
    intent VARCHAR(60) NOT NULL,
    agents_invoked JSONB NOT NULL DEFAULT '[]'::jsonb,
    step_count INT NOT NULL DEFAULT 0,
    tool_call_count INT NOT NULL DEFAULT 0,
    status VARCHAR(30) NOT NULL DEFAULT 'running', -- 'running' | 'completed' | 'blocked' | 'failed'
    latency_ms NUMERIC(10, 2),
    error_message TEXT,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_ai_agent_runs_user_started
    ON ai.agent_runs (user_id, started_at DESC);

-- 4. ai.tool_executions (Audited SQL / ML / KPI / RAG tool invocations)
CREATE TABLE IF NOT EXISTS ai.tool_executions (
    execution_id VARCHAR(64) PRIMARY KEY,
    run_id VARCHAR(64) NOT NULL REFERENCES ai.agent_runs(run_id) ON DELETE CASCADE,
    tool_name VARCHAR(80) NOT NULL,
    input_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    validated_sql TEXT,
    row_count INT,
    status VARCHAR(30) NOT NULL,                  -- 'success' | 'rejected' | 'error'
    duration_ms NUMERIC(10, 2),
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_tool_executions_run
    ON ai.tool_executions (run_id, executed_at ASC);

-- 5. ai.generated_insights (Deduplicated autonomous insights)
CREATE TABLE IF NOT EXISTS ai.generated_insights (
    insight_id VARCHAR(64) PRIMARY KEY,
    dedup_key VARCHAR(128) NOT NULL UNIQUE,       -- Prevents duplicate alerts for same event
    insight_category VARCHAR(60) NOT NULL,
    business_metric VARCHAR(80) NOT NULL,
    title VARCHAR(255) NOT NULL,
    summary TEXT NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    supporting_data JSONB NOT NULL DEFAULT '{}'::jsonb,
    source_reference VARCHAR(255) NOT NULL,
    recommended_investigation TEXT NOT NULL,
    review_status VARCHAR(30) NOT NULL DEFAULT 'new' CHECK (review_status IN ('new', 'reviewed', 'dismissed')),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    reviewed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_ai_insights_status_sev
    ON ai.generated_insights (review_status, severity, generated_at DESC);

-- 6. ai.recommendations
CREATE TABLE IF NOT EXISTS ai.recommendations (
    recommendation_id VARCHAR(64) PRIMARY KEY,
    run_id VARCHAR(64) REFERENCES ai.agent_runs(run_id) ON DELETE SET NULL,
    insight_id VARCHAR(64) REFERENCES ai.generated_insights(insight_id) ON DELETE SET NULL,
    business_problem TEXT NOT NULL,
    supporting_evidence TEXT NOT NULL,
    recommended_action TEXT NOT NULL,
    priority VARCHAR(20) NOT NULL CHECK (priority IN ('Low', 'Medium', 'High', 'Urgent')),
    expected_qualitative_benefit TEXT NOT NULL,
    uncertainty_limitation TEXT NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'acknowledged', 'completed', 'dismissed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 7. ai.generated_reports
CREATE TABLE IF NOT EXISTS ai.generated_reports (
    report_id VARCHAR(64) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL DEFAULT 'default_analyst',
    report_type VARCHAR(50) NOT NULL,             -- 'executive' | 'sales' | 'customer' | 'operational' | 'forecasting' | 'risk'
    cadence VARCHAR(20) NOT NULL DEFAULT 'monthly', -- 'daily' | 'weekly' | 'monthly'
    title VARCHAR(255) NOT NULL,
    report_payload JSONB NOT NULL,
    data_sources JSONB NOT NULL DEFAULT '[]'::jsonb,
    limitations TEXT NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_reports_user_date
    ON ai.generated_reports (user_id, generated_at DESC);

-- 8. ai.feedback
CREATE TABLE IF NOT EXISTS ai.feedback (
    feedback_id VARCHAR(64) PRIMARY KEY,
    conversation_id VARCHAR(64) REFERENCES ai.conversations(conversation_id) ON DELETE CASCADE,
    message_id VARCHAR(64),
    user_id VARCHAR(64) NOT NULL DEFAULT 'default_analyst',
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    is_helpful BOOLEAN NOT NULL,
    comment TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 9. ai.audit_logs (Security, SQL validation, prompt-injection & authorization logs)
CREATE TABLE IF NOT EXISTS ai.audit_logs (
    audit_id VARCHAR(64) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    user_role VARCHAR(32) NOT NULL,
    event_type VARCHAR(60) NOT NULL,              -- 'sql_validation' | 'prompt_guard' | 'authz_check' | 'rate_limit'
    decision VARCHAR(20) NOT NULL CHECK (decision IN ('allowed', 'blocked', 'flagged')),
    reason TEXT,
    payload_hash VARCHAR(64),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ai_audit_logs_decision
    ON ai.audit_logs (event_type, decision, created_at DESC);
