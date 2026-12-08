# FastAPI REST API Reference & Endpoint Specification

**Base URL**: `http://localhost:8000/api/v1`  
**Interactive Swagger UI**: `http://localhost:8000/docs`  
**ReDoc Documentation**: `http://localhost:8000/redoc`  
**Authentication**: Open in Development Mode; Header Token Guard compatible  

---

## 1. Health & System Probes

### `GET /health`
- **Description**: Lightweight health probe for Docker and Kubernetes orchestrators.
- **Response**: `200 OK`
  ```json
  {
    "status": "healthy",
    "version": "1.0.0",
    "timestamp": "2026-11-23T11:40:00Z"
  }
  ```

### `GET /api/v1/health`
- **Description**: Versioned application liveness probe.
- **Response**: `200 OK`

---

## 2. Dataset Management & Ingestion

### `GET /api/v1/datasets`
- **Description**: Lists all 9 registered Olist datasets, filesystem existence, size, and SHA-256 checksums.
- **Response**: `200 OK` (Array of `DatasetMetadata`)

### `GET /api/v1/datasets/{dataset_id}`
- **Description**: Returns detailed schema contract, primary keys, and expected staging table for a single dataset.
- **Parameters**: `dataset_id` (e.g., `orders`, `customers`, `products`)

### `POST /api/v1/datasets/upload`
- **Description**: Multipart CSV file upload with path sanitization and 200MB size ceiling.
- **Request**: `multipart/form-data` with `file: UploadFile`
- **Response**: `201 Created`

### `GET /api/v1/datasets/{dataset_id}/preview`
- **Description**: Returns top $N$ sample rows and column names.
- **Query Params**: `limit` (default 50, max 200)

---

## 3. ETL Pipeline Orchestration

### `GET /api/v1/pipelines`
- **Description**: Lists historical pipeline execution runs, execution durations, records extracted, and outcomes.

### `POST /api/v1/pipelines/run`
- **Description**: Asynchronously launches the complete 7-stage ETL pipeline.
- **Request Body**:
  ```json
  {
    "mode": "full",
    "batch_size": 50000,
    "stages": ["category_translation", "customers", "orders", "order_items"]
  }
  ```
- **Response**: `202 Accepted`
  ```json
  {
    "run_id": "978e3c5f-e19b-426c-a923-14619dd90633",
    "status": "RUNNING",
    "started_at": "2026-11-23T11:50:00Z"
  }
  ```

### `POST /api/v1/pipelines/{run_id}/retry`
- **Description**: Retries a previously failed execution run.

---

## 4. Data Quality & Reliability Engine

### `GET /api/v1/quality/summary`
- **Description**: Retrieves composite overall quality score (0-100%) and individual pillar category scores.
- **Response**: `200 OK`
  ```json
  {
    "overall_quality_score": 99.6,
    "total_checks_evaluated": 28,
    "passed_checks": 27,
    "failed_checks": 1,
    "category_scores": {
      "completeness": 99.8,
      "uniqueness": 100.0,
      "validity": 99.4,
      "consistency": 98.9,
      "referential_integrity": 100.0
    }
  }
  ```

### `GET /api/v1/quality/checks`
- **Description**: Returns all individual rule checks, statuses (`PASSED`/`FAILED`), and failure counts.

### `GET /api/v1/quality/rejected`
- **Description**: Quarantined records log with explicit failure reasons.

---

## 5. Analytics & Business Intelligence

### `GET /api/v1/analytics/overview`
- **Description**: Executive KPI card metrics (Total Net Revenue, Total Orders, Total Customers, AOV, Delivery SLAs, CSAT).

### `GET /api/v1/analytics/sales`
- **Query Params**: `granularity` (`daily` | `monthly`), `start_date`, `end_date`
- **Description**: Aggregated time-series revenue and order volume trends.

### `GET /api/v1/analytics/products`
- **Query Params**: `limit` (default 10, max 100)
- **Description**: Product categories ranked by merchandise revenue, unit volume, and Pareto contribution.

### `GET /api/v1/analytics/customers`
- **Description**: Customer lifecycle metrics, repeat purchase rate, and RFM segmentation distribution.

### `GET /api/v1/analytics/geography`
- **Description**: State-by-state order volumes, net revenue, average freight, and delivery duration.

### `GET /api/v1/analytics/delivery`
- **Description**: Carrier on-time percentage, turnaround days, and delivery SLA performance.

### `GET /api/v1/analytics/payments`
- **Description**: Payment method volume, transaction share, and installment averages.

### `GET /api/v1/analytics/reviews`
- **Description**: Customer satisfaction distribution (1 to 5 stars) and average CSAT by category.

---

## 6. KPI Engine & Documentation

### `GET /api/v1/kpis`
- **Description**: Returns standardized KPI documentation glossary (business meaning, formulas, SQL snippets, limitations).

### `GET /api/v1/kpis/{kpi_id}`
- **Description**: Query specific KPI contract definition.

---

## 7. Monitoring & Observability

### `GET /api/v1/monitoring/system-status`
- **Description**: Real-time health diagnostics, PostgreSQL connectivity status, connection pool statistics, and active pipelines.

### `GET /api/v1/monitoring/logs`
- **Query Params**: `run_id` (optional filter), `limit` (default 100)
- **Description**: Streaming execution log entries.

---

## 8. Report Export Service

### `GET /api/v1/reports/export`
- **Query Params**: `report_type` (`sales` | `customers` | `logistics` | `quality`), `format` (`csv` | `json`)
- **Description**: Streams downloadable analytical reports with `Content-Disposition: attachment`.
