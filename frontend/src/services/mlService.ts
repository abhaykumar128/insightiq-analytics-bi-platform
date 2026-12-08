import { api } from './api';

export interface MLModelSummary {
  model_id: string;
  model_name: string;
  model_type: 'statistical_baseline' | 'xgboost' | 'lstm' | string;
  task_type: string;
  target_metric: string;
  model_version: string;
  dataset_fingerprint: string;
  data_source?: string;
  artifact_path: string;
  is_active: boolean;
  status: string;
  val_metrics: { mae?: number; rmse?: number; wape?: number; mape?: number };
  test_metrics: { mae?: number; rmse?: number; wape?: number; mape?: number };
  backtest_metrics: Record<string, number>;
  hyperparameters: Record<string, unknown>;
  interval_half_width?: number;
  registered_at?: string;
  promoted_at?: string;
}

export interface ForecastPoint {
  prediction_id: string;
  forecast_date: string;
  predicted_value: number;
  lower_bound: number;
  upper_bound: number;
  confidence_level: number;
}

export interface HistoricalPoint {
  metric_date: string;
  actual_value: number;
}

export interface ForecastPayload {
  model_id: string;
  model_name: string;
  model_type: string;
  target_metric: string;
  horizon_days: number;
  dimension_type: string;
  dimension_value: string;
  data_source: string;
  generated_at: string;
  historical: HistoricalPoint[];
  forecasts: ForecastPoint[];
  explanations?: Record<string, LocalShapExplanation>;
}

export interface AnomalyRecord {
  anomaly_id: string;
  detection_timestamp: string;
  metric_date: string;
  affected_metric: string;
  metric_label: string;
  observed_value: number;
  expected_min: number;
  expected_max: number;
  percentage_deviation: number;
  anomaly_score: number;
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
  affected_category?: string;
  affected_region?: string;
  detection_method: string;
  supporting_evidence: Record<string, unknown>;
  investigation_status: string;
}

export interface AnomalyInvestigation {
  investigation_id: string;
  anomaly_id: string;
  summary: string;
  contributing_factors: Array<{
    factor: string;
    metric_key: string;
    baseline_28d_avg: number;
    observed_value: number;
    pct_change: number;
    impact_score: number;
  }>;
  dimension_breakdowns: {
    top_categories?: Array<{ category: string; observed: number; baseline_avg: number; pct_change: number }>;
    top_regions?: Array<{ state: string; observed: number; baseline_avg: number; pct_change: number }>;
  };
  data_completeness_check: {
    has_daily_record: boolean;
    baseline_days_available: number;
    missing_source_data_suspected: boolean;
  };
  recommended_actions: string[];
  causal_disclaimer: string;
  created_at: string;
}

export interface GlobalShapFeature {
  feature: string;
  label: string;
  mean_abs_shap: number;
  importance_pct: number;
}

export interface LocalShapExplanation {
  scope?: string;
  prediction_id?: string;
  base_value: number;
  predicted_value: number;
  top_contributions: Array<{
    feature: string;
    label: string;
    feature_value: number;
    shap_value: number;
    direction: 'positive' | 'negative';
  }>;
  narrative: string;
  disclaimer: string;
}

export interface MLMonitoringPayload {
  active_revenue_model: MLModelSummary | null;
  active_orders_model: MLModelSummary | null;
  training_runs: Array<{
    job_id: string;
    target_metric: string;
    horizon_days: number;
    trigger_source: string;
    status: string;
    progress_pct: number;
    current_stage?: string;
    best_model_id?: string;
    started_at: string;
    completed_at?: string;
  }>;
  drift_reports: Array<{
    drift_id: string;
    model_id: string;
    overall_drift_detected: boolean;
    drift_score: number;
    psi_threshold: number;
    feature_drift_details: Record<string, { psi: number; drift_detected: boolean; reference_mean: number; current_mean: number }>;
    evaluated_at: string;
  }>;
}

export const mlService = {
  getModels: () => api.get<MLModelSummary[]>('/ml/models'),

  getForecasts: (params: {
    target_metric?: string;
    horizon_days?: number;
    dimension_type?: string;
    dimension_value?: string;
    model_type?: string;
  }) => {
    const qs = new URLSearchParams();
    if (params.target_metric) qs.set('target_metric', params.target_metric);
    if (params.horizon_days) qs.set('horizon_days', String(params.horizon_days));
    if (params.dimension_type) qs.set('dimension_type', params.dimension_type);
    if (params.dimension_value) qs.set('dimension_value', params.dimension_value);
    if (params.model_type) qs.set('model_type', params.model_type);
    return api.get<ForecastPayload>(`/ml/forecasts?${qs.toString()}`);
  },

  listAnomalies: (severity?: string) => {
    const qs = severity && severity !== 'ALL' ? `?severity=${encodeURIComponent(severity)}` : '';
    return api.get<{
      data_source: string;
      detected_at: string;
      total_anomalies: number;
      severity_counts: Record<string, number>;
      anomalies: AnomalyRecord[];
    }>(`/ml/anomalies${qs}`);
  },

  detectAnomalies: (limit = 25) =>
    api.post<{ total_anomalies: number; anomalies: AnomalyRecord[] }>('/ml/anomalies/detect', { limit }),

  getAnomalyInvestigation: (anomalyId: string) =>
    api.get<AnomalyInvestigation>(`/ml/anomalies/${anomalyId}/investigation`),

  getGlobalExplainability: () =>
    api.get<{
      scope: string;
      model_id: string;
      model_name: string;
      global_importance: GlobalShapFeature[];
      disclaimer: string;
    }>('/ml/explainability/global'),

  getPredictionExplainability: (predictionId: string) =>
    api.get<LocalShapExplanation>(`/ml/explainability/${predictionId}`),

  getMonitoring: () => api.get<MLMonitoringPayload>('/ml/monitoring'),

  triggerTraining: (payload: { target_metric: string; horizon_days: number; force_retrain?: boolean }) =>
    api.post<{ job_id: string; status: string; progress_pct: number; current_stage?: string }>('/ml/train', payload),

  getTrainingStatus: (jobId: string) =>
    api.get<{ job_id: string; status: string; progress_pct: number; current_stage?: string; error_message?: string }>(
      `/ml/training/${jobId}`
    ),

  rollbackModel: (modelId: string, targetMetric: string) =>
    api.post<MLModelSummary>(`/ml/models/${modelId}/rollback`, { target_metric: targetMetric }),
};
