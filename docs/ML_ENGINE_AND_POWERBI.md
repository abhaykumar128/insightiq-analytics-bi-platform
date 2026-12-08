# Intelligent Predictive Analytics & Machine Learning Engine

## 1. Architecture Overview

The Machine Learning Engine extends the Analytics Engineering & BI Platform from descriptive reporting to proactive forecasting, unsupervised anomaly detection, automated dimensional risk investigation, SHAP explainability, and lightweight MLOps.

- **ML Package (`machine_learning/`)**: Decoupled data access, leakage-free feature engineering, forecasting models (Seasonal Baseline, Tuned XGBoost, PyTorch LSTM), anomaly detectors (Rolling Z-Score, Isolation Forest, PyTorch Autoencoder), SHAP explainability, PSI drift monitoring, and model registry.
- **Database Schema (`database/migrations/008_create_ml_schema.sql`, `009_create_ml_powerbi_views.sql`)**: Dedicated `ml` schema (`model_registry`, `training_runs`, `model_metrics`, `forecasts`, `anomalies`, `anomaly_investigations`, `prediction_history`, `drift_reports`) plus Power BI analytical views in `analytics.*`.
- **FastAPI Endpoints (`backend/app/api/routes/ml.py`)**: Non-blocking background training and REST endpoints under `/api/v1/ml/*`.
- **Frontend (`frontend/src/pages/`)**: `PredictiveOverviewPage`, `SalesForecastingPage`, `BusinessAnomalyMonitorPage`, `ExplainableAIPage`, and `MLModelManagementPage` under **AI & Predictive Analytics**.

---

## 2. Models & Evaluation Methodology

### Forecasting Models
1. **Model A — Statistical Baseline (`baseline.py`)**: 7-day Seasonal Naive, Naive, and Moving Average baselines.
2. **Model B — XGBoost Regressor (`xgboost_model.py`)**: Trained on 20 strictly causal features (`day_of_week`, `month`, `quarter`, `is_weekend`, Brazilian retail events, cyclical encodings, `lag_1/7/14/28`, and shifted rolling means/stds) with chronological validation hyperparameter tuning.
3. **Model C — PyTorch LSTM (`lstm_model.py`)**: 2-layer LSTM with dropout, MinMax scaling fit strictly on training data, early stopping, validation loss tracking, and `.pt` checkpointing (trained only when `>= 180` days of history exist).

### Chronological Evaluation & Backtesting
- Data is split strictly chronologically (Train -> Validation 30d -> Test 30d) without random shuffling.
- Metrics computed: **MAE**, **RMSE**, **WAPE**, and safe **MAPE**.
- **Prediction Intervals**: Computed empirically from validation residual quantiles (`90%` confidence level) scaled by `sqrt(1 + step / 14)` over multi-step horizons.
- **Model Selection**: Active model promotion is governed by validation RMSE/WAPE gates rather than assuming deep learning outperforms tree/statistical models.

---

## 3. Anomaly Detection & Severity Thresholds

- **Rolling Statistical Z-Score (`statistical_baseline.py`)**: Trailing 28-day causal window (`shift(1)`) across `total_revenue`, `total_orders`, `average_order_value`, `cancellation_rate`, `avg_delivery_days`, and `late_delivery_rate`.
  - **Low**: `|z| >= 2.0`
  - **Medium**: `|z| >= 2.8`
  - **High**: `|z| >= 3.5`
  - **Critical**: `|z| >= 4.5`
- **Isolation Forest (`isolation_forest.py`)**: Multivariate KPI scoring (`contamination = 0.04`).
- **PyTorch Autoencoder (`autoencoder.py`)**: Reconstruction-error anomaly detector when `>= 180` days of history exist.
- **Automated Investigation (`detect.py`)**: Decomposes secondary KPIs, category shares, regional shares, and data completeness; ranks co-moving factors while explicitly distinguishing statistical association from confirmed causation.

---

## 4. Power BI Integration (`009_create_ml_powerbi_views.sql`)

Connect Power BI Desktop to PostgreSQL (`analytics_warehouse`) and import:
- `analytics.v_ml_historical_vs_predicted_revenue` (use `record_type` legend to separate `ACTUAL` from `FORECAST`)
- `analytics.v_ml_forecasted_sales`
- `analytics.v_ml_detected_anomalies`
- `analytics.v_ml_model_evaluation_metrics`
- `analytics.v_ml_regional_forecasts`
- `analytics.v_ml_category_forecasts`

**Suggested Visuals**:
- Line & Area Combo Chart: `metric_date` on X-axis, `revenue_value` on Y-axis, `record_type` in Legend, `lower_bound`/`upper_bound` error bands.
- Anomaly Table / Matrix: `metric_date`, `affected_metric`, `severity`, `percentage_deviation`, `investigation_summary`.
- Model Scorecard: `model_name`, `split_type`, `mae`, `rmse`, `wape`.

---

## 5. Execution Commands

```bash
# Train models & populate registry
python -c "from machine_learning.pipelines import MLOrchestrator; print(MLOrchestrator().run_training_pipeline('revenue', 30, force_retrain=True))"

# Run ML & API automated tests
python -m pytest machine_learning/tests/test_ml_engine.py -v

# Start FastAPI backend
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Build frontend
cd frontend && npm run build
```

---

## 6. Known Limitations

- When PostgreSQL or raw Olist CSVs are offline, `WarehouseReader` falls back to the deterministic Olist-calibrated reference loader (`olist_reference_loader.py`).
- Profit/margin forecasting is intentionally omitted because verified product cost data is not present in the Olist dataset.
- SHAP values reflect predictive feature attribution relative to the training baseline and do not establish causal proof.
