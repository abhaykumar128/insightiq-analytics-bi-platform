# ETL Pipeline Operational Guide

**Engine**: Python 3.13 / Pandas 2.2  
**Target**: PostgreSQL 16 Data Warehouse  
**Execution Modes**: CLI Script, FastAPI REST Endpoint, or Automated Trigger  

---

## 1. Quick Start Execution

### Method 1: Python CLI Execution
From the project root:
```bash
# Full ETL Pipeline execution
python -m etl.pipeline --mode full --chunksize 50000

# Run specific stages only
python -m etl.pipeline --stages customers orders order_items
```

### Method 2: Trigger via REST API
```bash
curl -X POST "http://localhost:8000/api/v1/pipelines/run" \
     -H "Content-Type: application/json" \
     -d '{"mode": "full", "batch_size": 50000}'
```

### Method 3: Trigger from the Web Frontend
1. Navigate to `http://localhost:3000/etl-pipeline`.
2. Review the 6-stage execution diagram.
3. Click **"Run Full Pipeline"** and confirm.
4. Watch live stage execution progress and view summary metrics upon completion.

---

## 2. Directory Structure & File Ingestion

Raw Olist CSV files must be placed in `data/raw/`:
```
data/
├── raw/
│   ├── olist_customers_dataset.csv
│   ├── olist_orders_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   ├── olist_geolocation_dataset.csv
│   └── product_category_name_translation.csv
├── staging/      (Intermediate processed parquets/chunks)
├── rejected/     (Quarantined invalid/corrupt CSV records)
└── sample/       (Top 100 sample records for offline UI preview)
```

---

## 3. Configuration Settings (`etl/config.py`)

| Parameter | Default | Purpose |
|---|---|---|
| `DEFAULT_CHUNK_SIZE` | `50000` | Number of CSV rows per extraction chunk to bound RAM usage |
| `MAX_NULL_TOLERANCE` | `0.05` | 5% maximum null threshold for non-PK attributes |
| `DEFAULT_QUALITY_WEIGHTS` | See below | Relative weight of each data quality pillar |

### Default Data Quality Weights:
- **Completeness**: `0.30` (30%)
- **Uniqueness**: `0.20` (20%)
- **Validity**: `0.25` (25%)
- **Consistency**: `0.15` (15%)
- **Referential Integrity**: `0.10` (10%)

---

## 4. Quarantined Records Management

When invalid records are detected during the cleaning or validation stage:
1. Valid rows proceed down the pipeline to PostgreSQL.
2. Invalid rows are isolated and written to `data/rejected/{dataset_key}_rejected.csv`.
3. To inspect rejected records:
   - Navigate to **Data Quality** (`/data-quality`) in the frontend UI.
   - Switch to the **"Rejected Records"** tab to view the rejection reasons and timestamp logs.
   - Or query `monitoring.rejected_records` directly in PostgreSQL.

---

## 5. Troubleshooting & Diagnostics

- **Missing Files**: If an input CSV is missing, the extractor logs a `WARNING` and safely skips that dataset, continuing with available stages.
- **PostgreSQL Offline**: If the database is unreachable, the pipeline logs an alert and saves outputs locally in `data/processed/` without crashing.
- **Log Files**: Logs are written to `logs/etl_pipeline.log` in JSON/structured format for audit review.
