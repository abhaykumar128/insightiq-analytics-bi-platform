# Backend REST API Specification & Endpoint Documentation

The **Analytics Engineering & BI Reporting API** exposes datasets, background ETL pipeline jobs, data quality assertion summaries, standardized KPIs, analytical queries, and downloadable reports.

**Base URL**: `http://localhost:8000/api/v1`  
**Interactive Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)  
**ReDoc Reference**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 1. Datasets & Ingestion Endpoints

### 1.1 `GET /api/v1/datasets`
Returns metadata and status for all registered Olist datasets.
- **Response `200 OK`**:
```json
[
  {
    "id": "orders",
    "file_name": "olist_orders_dataset.csv",
    "file_path": ".../data/raw/olist_orders_dataset.csv",
    "exists_on_disk": true,
    "size_bytes": 17644622,
    "size_formatted": "16.8 MB",
    "checksum": "a8f7e3...",
    "expected_columns": ["order_id", "customer_id", "order_status", "..."],
    "staging_table": "stg_orders",
    "primary_key": ["order_id"]
  }
]
```

### 1.2 `GET /api/v1/datasets/{id}/preview`
Returns first N rows of the dataset as JSON.
- **Query Parameters**: `limit` (int, default=15, max=100)
- **Response `200 OK`**:
```json
{
  "dataset_id": "orders",
  "columns": ["order_id", "customer_id", "order_status", "..."],
  "total_preview_rows": 15,
  "rows": [
    {
      "order_id": "e481f51cbdc54678b7cc49136f2d6af7",
      "customer_id": "9ef432eb6251297304e76186b10a928d",
      "order_status": "delivered"
    }
  ]
}
```

### 1.3 `POST /api/v1/datasets/upload`
Uploads a raw CSV file and stores it safely in `data/raw/`.
- **Request**: Multipart Form Data (`file: UploadFile`)
- **Response `201 Created`**:
```json
{
  "dataset_id": "orders",
  "file_name": "olist_orders_dataset.csv",
  "size_bytes": 17644622,
  "checksum": "a8f7e3...",
  "message": "File 'olist_orders_dataset.csv' uploaded successfully (16.8 MB)."
}
```

---

## 2. Pipeline Execution Endpoints

### 2.1 `POST /api/v1/pipelines/run`
Asynchronously triggers an ETL pipeline run in the background. Enforces concurrency locks.
- **Request Body**:
```json
{
  "mode": "full",
  "dataset": null,
  "force": false
}
```
- **Response `202 Accepted`**:
```json
{
  "run_id": "8c42d3e1-7c98-4c31-b841-d6ea0971b3e8",
  "pipeline_name": "olist_etl_full",
  "status": "RUNNING",
  "start_time": "2026-11-23T10:45:00.000Z",
  "triggered_by": "api"
}
```

### 2.2 `GET /api/v1/pipelines`
Lists historical execution runs with record counts and duration.
- **Query Parameters**: `limit` (default=50), `offset` (default=0)

### 2.3 `POST /api/v1/pipelines/{run_id}/retry`
Re-executes a failed pipeline run in background.

---

## 3. Data Quality Endpoints

### 3.1 `GET /api/v1/quality/summary`
Returns platform reliability score (0-100%) and 5-category breakdown.
- **Response `200 OK`**:
```json
{
  "overall_quality_score": 98.7,
  "total_checks_evaluated": 42,
  "passed_checks": 40,
  "failed_checks": 2,
  "warnings": 0,
  "category_scores": {
    "completeness": 99.1,
    "uniqueness": 100.0,
    "validity": 98.5,
    "consistency": 97.4,
    "referential_integrity": 98.0
  }
}
```

### 3.2 `GET /api/v1/quality/issues`
Lists active failing assertions or contract violations.

---

## 4. Analytics & BI Endpoints

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/analytics/overview` | `GET` | Executive dashboard KPI summary card (Revenue, Orders, Customers, AOV, SLAs, CSAT). |
| `/api/v1/analytics/sales` | `GET` | Daily/Monthly sales trends, AOV, and MoM growth rate (`granularity=daily|monthly`). |
| `/api/v1/analytics/products` | `GET` | Category sales rankings, unit volumes, and pareto sales contribution %. |
| `/api/v1/analytics/customers` | `GET` | Customer cohorts, repeat purchase rate, and customer lifetime value. |
| `/api/v1/analytics/geography` | `GET` | State-level and city-level distribution of customers and merchandise spend. |
| `/api/v1/analytics/delivery` | `GET` | Logistics transit duration, on-time SLA compliance, and cancellation rates. |
| `/api/v1/analytics/payments` | `GET` | Payment instrument distribution, tender value, and installment averages. |
| `/api/v1/analytics/reviews` | `GET` | Customer CSAT rating distribution (1 to 5 stars) and response latency. |

---

## 5. Reusable Business KPI Endpoints

- `GET /api/v1/kpis`: Complete catalogue of all defined KPIs with business definitions, formulas, units, and live values.
- `GET /api/v1/kpis/{metric_name}`: Detailed breakdown for a specific metric (e.g. `total_revenue`, `average_order_value`, `on_time_delivery_rate`).

---

## 6. Report Center & Monitoring

- `GET /api/v1/monitoring/system-status`: Live database health, background workers, and disk consumption in `data/`.
- `GET /api/v1/monitoring/logs`: Execution log stream.
- `GET /api/v1/reports/export`: Streams downloadable CSV or JSON reports (`report_type=sales|delivery|products|quality|kpis`, `format=csv|json`).
