-- ==============================================================================
-- Migration: 009_create_ml_powerbi_views.sql
-- Description: Power BI Analytical Views for ML Forecasts, Anomalies, and Metrics
-- Schema: analytics
-- Ensures forecast values are strictly separated from historical actual values.
-- ==============================================================================

-- 1. Forecasted Sales (Global Daily Revenue & Orders)
CREATE OR REPLACE VIEW analytics.v_ml_forecasted_sales AS
SELECT
    f.forecast_id,
    f.prediction_id,
    f.forecast_date,
    f.horizon_days,
    f.target_metric,
    f.predicted_value,
    f.lower_bound,
    f.upper_bound,
    f.confidence_level,
    mr.model_name,
    mr.model_version,
    mr.is_active AS is_active_model,
    f.generated_at
FROM ml.forecasts f
JOIN ml.model_registry mr ON f.model_id = mr.model_id
WHERE f.dimension_type = 'global'
  AND mr.is_active = TRUE;

COMMENT ON VIEW analytics.v_ml_forecasted_sales IS 'Active global revenue and order forecasts with residual prediction intervals';

-- 2. Historical vs Predicted Revenue (Clearly separated by record_type)
CREATE OR REPLACE VIEW analytics.v_ml_historical_vs_predicted_revenue AS
SELECT
    ds.full_date AS metric_date,
    'ACTUAL'::VARCHAR(16) AS record_type,
    ds.total_product_revenue AS revenue_value,
    ds.total_product_revenue AS lower_bound,
    ds.total_product_revenue AS upper_bound,
    ds.total_orders AS order_volume,
    'warehouse.fact_orders'::VARCHAR(100) AS data_source,
    NULL::INT AS horizon_days
FROM analytics.v_daily_sales ds
WHERE ds.total_orders > 0

UNION ALL

SELECT
    f.forecast_date AS metric_date,
    'FORECAST'::VARCHAR(16) AS record_type,
    f.predicted_value AS revenue_value,
    f.lower_bound,
    f.upper_bound,
    NULL::BIGINT AS order_volume,
    mr.model_name AS data_source,
    f.horizon_days
FROM ml.forecasts f
JOIN ml.model_registry mr ON f.model_id = mr.model_id
WHERE f.target_metric = 'revenue'
  AND f.dimension_type = 'global'
  AND mr.is_active = TRUE;

COMMENT ON VIEW analytics.v_ml_historical_vs_predicted_revenue IS 'Combined timeline strictly separating ACTUAL historical revenue from ML FORECAST values';

-- 3. Detected Business Anomalies
CREATE OR REPLACE VIEW analytics.v_ml_detected_anomalies AS
SELECT
    a.anomaly_id,
    a.detection_timestamp,
    a.metric_date,
    a.affected_metric,
    a.observed_value,
    a.expected_min,
    a.expected_max,
    a.percentage_deviation,
    a.anomaly_score,
    a.severity,
    a.affected_category,
    a.affected_seller,
    a.affected_region,
    a.detection_method,
    a.investigation_status,
    ai.summary AS investigation_summary
FROM ml.anomalies a
LEFT JOIN ml.anomaly_investigations ai ON a.anomaly_id = ai.anomaly_id;

COMMENT ON VIEW analytics.v_ml_detected_anomalies IS 'Detected business anomalies enriched with automated investigation summaries';

-- 4. Model Evaluation Metrics
CREATE OR REPLACE VIEW analytics.v_ml_model_evaluation_metrics AS
SELECT
    mm.metric_id,
    mm.model_id,
    mm.model_name,
    mm.model_version,
    mr.model_type,
    mr.target_metric,
    mr.is_active,
    mm.dataset_version,
    mm.forecast_horizon,
    mm.split_type,
    mm.mae,
    mm.rmse,
    mm.wape,
    mm.mape,
    mm.evaluated_at
FROM ml.model_metrics mm
JOIN ml.model_registry mr ON mm.model_id = mr.model_id;

COMMENT ON VIEW analytics.v_ml_model_evaluation_metrics IS 'Chronological validation and test evaluation metrics across baseline, XGBoost, and LSTM models';

-- 5. Regional Forecasts
CREATE OR REPLACE VIEW analytics.v_ml_regional_forecasts AS
SELECT
    f.forecast_date,
    f.horizon_days,
    f.dimension_value AS customer_state,
    f.predicted_value AS predicted_revenue,
    f.lower_bound,
    f.upper_bound,
    mr.model_name,
    mr.model_version,
    f.generated_at
FROM ml.forecasts f
JOIN ml.model_registry mr ON f.model_id = mr.model_id
WHERE f.dimension_type = 'region'
  AND mr.is_active = TRUE;

COMMENT ON VIEW analytics.v_ml_regional_forecasts IS 'State-level regional sales forecasts for geographic Power BI visuals';

-- 6. Product Category Forecasts
CREATE OR REPLACE VIEW analytics.v_ml_category_forecasts AS
SELECT
    f.forecast_date,
    f.horizon_days,
    f.dimension_value AS category_name,
    f.predicted_value AS predicted_demand_revenue,
    f.lower_bound,
    f.upper_bound,
    mr.model_name,
    mr.model_version,
    f.generated_at
FROM ml.forecasts f
JOIN ml.model_registry mr ON f.model_id = mr.model_id
WHERE f.dimension_type = 'category'
  AND mr.is_active = TRUE;

COMMENT ON VIEW analytics.v_ml_category_forecasts IS 'Product category demand forecasts for category Power BI visuals';
