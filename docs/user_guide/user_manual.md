# Analytics Intelligence Platform — User Manual & Operations Guide

**Product**: Analytics Intelligence Platform  
**Target Audience**: Business Analysts, Analytics Engineers, Operations Leaders, C-Suite  
**Application URL**: `http://localhost:3000`  
**API Swagger URL**: `http://localhost:8000/docs`  

---

## 1. Getting Started & Platform Overview

The **Analytics Intelligence Platform** is an enterprise analytics solution providing end-to-end data ingestion, automated data quality scoring, dimensional data warehousing, interactive 3D pipeline visualization, and AI-powered business commentary.

### Application Layout & Navigation
The application features a responsive sidebar containing 11 primary sections:
1. **Executive Overview (`/`)**: High-level KPI scorecards and trend summaries.
2. **Data Sources (`/data-sources`)**: Registry of all 9 Olist CSV datasets with sizes, record counts, and status.
3. **Data Ingestion (`/data-ingestion`)**: Drag-and-drop CSV file uploader with validation.
4. **ETL Pipeline (`/etl-pipeline`)**: Visual 6-stage execution stepper and pipeline orchestration controls.
5. **3D Pipeline (`/pipeline-3d`)**: Interactive 3D WebGL data flow animation with node inspection.
6. **Data Quality (`/data-quality`)**: 5-category data quality scorecards (Completeness, Uniqueness, Validity, Consistency, Referential Integrity) and quarantined records browser.
7. **Data Warehouse (`/data-warehouse`)**: Star-schema dimension and fact table dictionary.
8. **Business Analytics (`/analytics/*`)**: In-depth analytical workspaces for Sales, Customers, Products, Geography, and Logistics.
9. **KPI Explorer (`/kpi-explorer`)**: Searchable metric definitions, formulas, and SQL snippets.
10. **Report Center (`/reports`)**: Downloadable report generator for PDF, CSV, and JSON.
11. **Settings (`/settings`)**: Warehouse connection settings and data governance thresholds.

---

## 2. Ingesting New Datasets

1. Click on **Data Ingestion** in the sidebar.
2. Drag and drop any Olist CSV file (e.g., `olist_orders_dataset.csv`) into the upload dropzone.
3. The platform validates the file format, enforces a 200MB size ceiling, and computes a SHA-256 checksum.
4. Click **"Upload & Verify"**. The file is saved safely into `data/raw/` with path traversal sanitization.
5. Once uploaded, the dataset appears in **Data Sources** with updated row counts and timestamps.

---

## 3. Running the ETL Pipeline & 3D Visualization

### Triggering Pipeline Execution
1. Navigate to **ETL Pipeline** (`/etl-pipeline`).
2. Review the 6 sequential stages:
   - **Extract**: Scans and streams raw files using chunks.
   - **Profile**: Computes nullability fractions and cardinality.
   - **Clean**: Strips whitespace, standardizes casing, and fixes Portuguese column names.
   - **Validate**: Evaluates all 5 quality pillars.
   - **Transform**: Generates surrogate keys, date dimension lookups, and Kimball tables.
   - **Load**: Commits atomic transactions into PostgreSQL staging and warehouse schemas.
3. Click **"Run Full Pipeline"** and confirm in the modal.
4. The pipeline executes asynchronously, updating stage status badges from `PENDING` to `RUNNING` to `COMPLETED`.

### Exploring the Interactive 3D Pipeline
1. Navigate to **3D Pipeline** (`/pipeline-3d`).
2. Interact with the 3D scene:
   - **Rotate**: Click and drag to orbit around the 3D pipeline spline.
   - **Zoom**: Scroll mouse wheel to zoom in on specific nodes.
   - **Inspect**: Click on any 3D node (e.g., *PostgreSQL Warehouse*, *Cleaning Engine*, *Validation Engine*) to open the glassmorphism detail drawer.
   - **Controls**: Use the top-right overlay to pause/resume particle flow, reset the camera angle, or toggle **2D Vector Fallback** on low-power devices.

---

## 4. Monitoring Data Quality & Quarantined Records

1. Navigate to **Data Quality** (`/data-quality`).
2. Review the **Overall Quality Score** (99.6% Grade A+).
3. Inspect the 5 category scorecards:
   - **Completeness (99.8%)**: Null key and mandatory column checks.
   - **Uniqueness (100.0%)**: Duplicate natural key detection.
   - **Validity (99.4%)**: Brazilian state abbreviation format, positive price bounds, 1-5 star review ranges.
   - **Consistency (98.9%)**: Delivery date $\ge$ purchase date validation.
   - **Referential Integrity (100.0%)**: Parent-child relationship checks.
4. Switch to the **"Rejected Records"** tab to view rows quarantined in `data/rejected/` along with failure reasons.
5. Export quality audits using the **"Export Report"** button (JSON or CSV).

---

## 5. Exploring Business Analytics Workspaces

### 5.1 Sales Analytics
- Review overall merchandise revenue ($R\$\,13.59M$), total orders ($99,441$), and AOV ($R\$\,136.67$).
- Analyze the seasonal holiday spike during the November 2017 Black Friday peak.
- Toggle between **Monthly** and **Daily** granularity.
- View payment method distributions ($73.9\%$ Credit Card, $19.0\%$ Boleto).

### 5.2 Customer Analytics & RFM Segmentation
- Explore customer base ($96,096$ unique buyers) and repeat customer rate ($3.1\%$).
- Inspect the interactive **RFM Segmentation Matrix**:
  - **Champions**: Highest recency, frequency, and monetary spend ($1,245$ buyers).
  - **Loyalists**: Consistent repeat buyers ($3,812$ buyers).
  - **Potential Loyalists**: Recent single-order high-ticket buyers.
  - **At Risk**: Customers who haven't ordered in $>180$ days.
  - **Hibernating**: Inactive accounts.

### 5.3 Product Analytics
- Top 10 categories by revenue (led by *beleza_saude* / Health & Beauty at $R\$\,1.25M$).
- Pareto analysis showing that the top 5 product categories generate $60.4\%$ of total platform revenue.

### 5.4 Geographic Analytics
- State revenue ranking led by **São Paulo (SP)** with $42.2\%$ of national orders.
- Regional freight disparity analysis showing $R\$\,15.15$ avg shipping in Southeast (SP/RJ) versus $R\$\,32.97$ in Northeast (PE/BA).

### 5.5 Operational & Carrier SLAs
- Average carrier delivery duration: $12.5$ business days.
- On-time delivery rate: $92.1\%$.
- Order status breakdown: $97.0\%$ delivered, $0.6\%$ canceled, $0.6\%$ unavailable.

---

## 6. AI Insights & Strategic Recommendations

In any analytics workspace, the platform integrates with **Google Gemini**:
- Click **"Generate AI Insights"** in the top-right header or analytical card.
- Gemini analyzes current KPI trends and generates:
  1. Executive Summary Commentary.
  2. Growth Drivers & Key Anomalies.
  3. Strategic Action Items for commercial and supply chain teams.
- If offline, the platform provides built-in analytical commentary without error.

---

## 7. Generating & Exporting Reports

1. Navigate to **Report Center** (`/reports`).
2. Select report category: **Executive Summary**, **Sales Performance**, **Customer RFM**, or **Logistics Audit**.
3. Choose export format: **PDF Executive Dossier**, **CSV Data Stream**, or **JSON Machine-Readable**.
4. Click **"Download Report"**. The backend streams the generated file directly to your browser with download audit logging.
