# Analytics Intelligence & Business Intelligence Reporting Platform

[![Production Build](https://img.shields.io/badge/Frontend-Vite%20%7C%20React%2019-61DAFB?logo=react&logoColor=white)](https://react.dev/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI%200.110-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/Warehouse-PostgreSQL%2016-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Data Pipeline](https://img.shields.io/badge/ETL-Python%203.13%20%7C%20Pandas%202.2-150458?logo=python&logoColor=white)](https://pandas.pydata.org/)
[![3D Visualization](https://img.shields.io/badge/3D%20Graphics-Three.js%20%7C%20R3F-black?logo=three.js&logoColor=white)](https://threejs.org/)
[![Power BI](https://img.shields.io/badge/Business%20Intelligence-Power%20BI%20%7C%20DAX-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![AI Insights](https://img.shields.io/badge/GenAI-Google%20Gemini%20API-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Tests](https://img.shields.io/badge/Tests-17%2F17%20Passed%20(100%25)-success)](file:///tests/run_all_tests.py)

---

## 1. Project Overview

The **Analytics Intelligence Platform** is a full-stack, enterprise-grade analytics engineering and business intelligence solution. It ingests, profiles, cleanses, validates, warehouses, and visualizes raw transactional data from the **Olist Brazilian E-Commerce dataset** (~1.5 million records).

Engineered according to modern data stack best practices, the platform provides:
- **7-Stage Python ETL Pipeline**: Memory-bounded chunked extraction, statistical profiling, Portuguese text normalization, schema repair, Kimball dimensional transformation, and atomic database loading.
- **5-Pillar Data Quality Engine**: Evaluates Completeness, Uniqueness, Validity, Consistency, and Referential Integrity with deterministic scoring (99.6% Grade A+) and quarantined rejected-records management.
- **PostgreSQL 16 Analytics Warehouse**: 5 logical database schemas (`raw`, `staging`, `warehouse`, `analytics`, `monitoring`) featuring a Kimball Star Schema with 6 conforming dimensions, 4 distinct fact tables, and 9 pre-aggregated analytical views.
- **FastAPI Asynchronous REST API**: Asynchronous SQLAlchemy 2.0 and `asyncpg` repository architecture serving enterprise KPI cards, RFM customer cohorts, logistics SLAs, CSAT reviews, and streaming reports, with graceful offline fallback.
- **Enterprise React 19 Frontend**: Dark/Light theme design system, 11 dedicated functional navigation areas, interactive Recharts visualizations, and drag-and-drop CSV ingestion.
- **Interactive 3D WebGL Pipeline Visualizer**: Animated Three.js and React Three Fiber 3D data pipeline with 60 spline particles, click-to-inspect node drawers, and 2D vector fallback.
- **Automated AI Commentary**: Integrated Google Gemini API generating executive summaries, anomaly detection, and strategic commercial recommendations.
- **Production Power BI Semantic Model**: Kimball star schema specifications, DirectQuery/Import configuration, 4-page dashboard layouts, and a production DAX measure library.

---

## 2. High-Level Architecture & End-to-End Data Flow

```mermaid
flowchart TD
    subgraph Data Sources [Data Sources Layer]
        CSV["9 Olist CSV Datasets\n(~1.5M Records)"]
        Upload["Web CSV Drag & Drop\n(200MB Guard & Sanitized)"]
    end

    subgraph ETL Engine [Python Data Engineering & Validation]
        Extract["DataExtractor\nChunked CSV Streaming"]
        Profile["DataProfiler\nType & Null Inference"]
        Clean["DataCleaner\nWhitespace & Typo Sanitization"]
        Quality["DataQualityEngine\n5 Quality Pillars"]
        Quarantine["Quarantine Sink\n(data/rejected/)"]
        Transform["DataTransformer\nSurrogate Keys & Kimball Facts"]
        Load["WarehouseLoader\nPostgreSQL Loader"]
    end

    subgraph PostgreSQL Warehouse [PostgreSQL 16 Analytics Warehouse]
        StagingSchema["staging.* (9 Landing Tables)"]
        WarehouseSchema["warehouse.* (6 Dims & 4 Facts)"]
        AnalyticsSchema["analytics.* (9 Pre-aggregated Views)"]
        MonitoringSchema["monitoring.* (Audit Logs & Quality Scores)"]
    end

    subgraph Serving & UI [FastAPI Backend & React Frontend]
        FastAPI["FastAPI 0.110 Async REST API\n(Asyncpg / SQLAlchemy 2.0)"]
        ReactUI["React 19 / TypeScript 5.8 UI\n(11 Sections, Recharts)"]
        ThreeD["Interactive 3D WebGL Pipeline\n(Three.js & R3F Spline)"]
        Gemini["Google Gemini API\n(Strategic Insights)"]
        PowerBI["Power BI Reporting Layer\n(Kimball Star Schema & DAX)"]
    end

    CSV --> Extract
    Upload --> Extract
    Extract --> Profile --> Clean --> Quality
    Quality -- "Valid Records" --> Transform --> Load
    Quality -- "Corrupt Records" --> Quarantine
    Load --> StagingSchema --> WarehouseSchema --> AnalyticsSchema
    Load --> MonitoringSchema
    AnalyticsSchema --> FastAPI
    MonitoringSchema --> FastAPI
    FastAPI --> ReactUI
    ReactUI --> ThreeD
    ReactUI --> Gemini
    WarehouseSchema --> PowerBI
    AnalyticsSchema --> PowerBI
```

---

## 3. Technology Stack

| Architectural Layer | Technologies & Libraries |
|---|---|
| **Frontend Web Application** | React 19, TypeScript 5.8, Vite 6.4, Tailwind CSS 3.4, React Router 7, Lucide Icons, Framer Motion |
| **Interactive 3D Graphics** | Three.js 0.182, React Three Fiber (R3F) 9.5, React Three Drei 10.7, Canvas WebGL 2.0 |
| **Charts & Data Visualization** | Recharts 3.7 (Area, Line, Bar, Composed, Pie, Treemap, Tooltip) |
| **Backend REST API** | Python 3.13, FastAPI 0.110, Uvicorn, Pydantic v2, Pydantic-Settings |
| **Database & ORM** | PostgreSQL 16 Alpine, SQLAlchemy 2.0, Asyncpg, Psycopg 3, B-Tree Indexes |
| **Data Engineering & ETL** | Python 3.13, Pandas 2.2, NumPy, Hashlib, UUID, JSON Lines |
| **Artificial Intelligence** | Google Gemini API (Interactions API / Structured Generative Prompts) |
| **Business Intelligence** | Microsoft Power BI Desktop, DAX Studio, Npgsql PostgreSQL Connector |
| **DevOps & Containerization** | Docker, Docker Compose, Multi-stage Nginx Alpine builds, Healthchecks |
| **Quality & Security Testing** | Python standard library `unittest`, `httpx` AsyncClient, TypeScript strict compiler |

---

## 4. Repository Structure

```
analytics-bi-platform/
├── frontend/                        # React 19 + TypeScript + Vite Web Application
│   ├── src/
│   │   ├── animations/              # 3D WebGL Three.js pipeline visualizer & controls
│   │   ├── components/              # 13 Reusable UI components & layouts (Sidebar, Header)
│   │   ├── pages/                   # 11 Dedicated application pages
│   │   ├── services/                # API client services & Gemini AI commentary
│   │   ├── types/                   # TypeScript schemas & analytical interfaces
│   │   └── styles/                  # Tailwind CSS tokens & dark/light theme definitions
│   ├── nginx.conf                   # Nginx reverse proxy & SPA configuration
│   └── Dockerfile                   # Multi-stage production build (Node 20 -> Nginx)
│
├── backend/                         # FastAPI High-Performance REST API
│   ├── app/
│   │   ├── api/routes/              # 8 API route modules (datasets, pipelines, quality, analytics)
│   │   ├── core/                    # Security, CORS, logging, and settings configuration
│   │   ├── database/                # SQLAlchemy async engine & resilient session management
│   │   ├── repositories/            # Warehouse SQL queries & analytical repositories
│   │   └── schemas/                 # Pydantic DTOs & request/response contracts
│   ├── tests/                       # Unit & integration tests
│   └── Dockerfile                   # Python 3.13 Slim Linux container
│
├── etl/                             # Python Data Pipeline Engine
│   ├── extraction/                  # Safe file readers, checksums, and chunked streamers
│   ├── profiling/                   # Dataset profiling and cardinality detection
│   ├── cleaning/                    # Data type casting, string stripping, and spelling repair
│   ├── validation/                  # 5-Pillar Data Quality Engine & scoring
│   ├── transformation/              # Kimball star schema transformer & date dimension generator
│   ├── loader/                      # PostgreSQL bulk staging & warehouse loader
│   ├── monitoring/                  # Pipeline execution logging and metrics tracker
│   └── pipeline.py                  # CLI & programmatic pipeline orchestrator
│
├── database/                        # PostgreSQL Warehouse Architecture
│   ├── schemas/                     # Logical schema definitions (raw, staging, warehouse, etc.)
│   ├── migrations/                  # Chronological DDL migrations (001-008)
│   ├── analytics/                   # Analytical reporting views & KPI marts
│   └── views/                       # Production materialized views
│
├── data/                            # File storage (gitignored except samples)
│   ├── raw/                         # Raw Olist CSV files
│   ├── staging/                     # Intermediate Parquet/CSV artifacts
│   ├── rejected/                    # Quarantined invalid records with failure reasons
│   └── sample/                      # Deterministic sample data for offline mode
│
├── powerbi/                         # Power BI Reporting Assets & Specifications
│   ├── data_model/                  # Star schema diagrams & relationship definitions
│   ├── dax/                         # Production DAX measure library
│   └── documentation/               # Measure dictionary & dashboard visual guidelines
│
├── docs/                            # Comprehensive Documentation Suite
│   ├── architecture/                # System architecture & ETL pipeline specifications
│   ├── database/                    # Schema dictionary, ERD, and dimensional models
│   ├── api/                         # OpenAPI endpoint reference & payload schemas
│   ├── etl/                         # Operational ETL guide & chunking settings
│   ├── powerbi/                     # Power BI setup, gateway, and visual layout guides
│   ├── user_guide/                  # End-to-end user manual
│   └── testing_and_security_report.md # Step 17 testing & security audit certification
│
├── tests/                           # Unified Automated Test Suite
│   └── run_all_tests.py             # 17-test runner (100% passed)
│
├── .env.example                     # Root environment variable template
├── .gitignore                       # Git ignore rules for secrets, builds, and data
├── docker-compose.yml               # Multi-container orchestration (Warehouse, Backend, Frontend)
└── README.md                        # Master project documentation
```

---

## 5. Dataset Description (Brazilian E-Commerce / Olist)

The project models the real-world **Olist Brazilian E-Commerce public dataset**, comprising ~100k customer orders placed across Brazilian marketplaces between 2016 and 2018:
1. `olist_customers_dataset.csv`: 99,441 customer keys, unique buyer IDs, and postal zip prefixes.
2. `olist_orders_dataset.csv`: 99,441 purchase orders with timestamps (purchased, approved, carrier dispatched, customer delivered, estimated delivery).
3. `olist_order_items_dataset.csv`: 112,650 line-item SKUs detailing item prices and shipping freight fees.
4. `olist_products_dataset.csv`: 32,951 distinct products with physical dimensions, weights, and category names.
5. `olist_sellers_dataset.csv`: 3,095 registered marketplace merchants and merchant states.
6. `olist_order_payments_dataset.csv`: 103,886 tender transactions (credit card, boleto, voucher, debit card) and installments.
7. `olist_order_reviews_dataset.csv`: 99,224 customer satisfaction reviews (1 to 5 stars) and review submission dates.
8. `olist_geolocation_dataset.csv`: 1,000,163 Brazilian postal zip code prefixes mapped to latitude and longitude coordinates.
9. `product_category_name_translation.csv`: 71 Portuguese-to-English product category mappings.

---

## 6. Anti-Double-Counting & Data Governance Principles

> [!IMPORTANT]
> **Strict Anti-Double-Counting Rules**:
> 1. **Header vs. Item Grain Separation**: The dataset has two distinct transactional levels: Order Headers (`fact_orders`, 99,441 rows) and Order Line Items (`fact_order_items`, 112,650 rows). Joining header-level tables directly to item tables without aggregation will artificially multiply header metrics (such as order counts or delivery delays) by the number of line items in that order.
> 2. **COGS Limitation**: The Olist dataset does **not** include merchant product acquisition costs (COGS); courier shipping freight is postage paid to carriers, not merchant profit. The platform reports **Net Merchandise Revenue** and **Gross Merchandise Value (GMV)**, strictly prohibiting speculative profit margins.
> 3. **Single Cross-Filter Direction**: In Power BI, all dimension-to-fact relationships enforce single-direction filtering (`1 -> *`), preventing circular or ambiguous filter propagation.

---

## 7. PostgreSQL 5-Schema Architecture

The relational database `analytics_warehouse` organizes data across five distinct logical schemas:

1. `raw`: External and temporary boundaries for intake validation.
2. `staging`: 9 operational landing tables (`stg_customers`, `stg_orders`, `stg_order_items`, `stg_products`, `stg_sellers`, `stg_payments`, `stg_reviews`, `stg_geolocation`, `stg_category_translation`) with standardized column names and parsed timestamps.
3. `warehouse`: The permanent Kimball Star Schema consisting of 6 conforming dimensions and 4 facts with surrogate keys (`BIGSERIAL`) and date surrogate keys (`YYYYMMDD`).
4. `analytics`: Pre-aggregated reporting views and KPI data marts optimized for dashboard latency.
5. `monitoring`: Operational pipeline audit tables (`pipeline_runs`, `pipeline_logs`, `data_quality_results`, `rejected_records`).

---

## 8. Kimball Dimensional Model (Star Schema)

```
                  ┌──────────────┐
                  │   dim_date   │
                  └──────┬───────┘
                         │ 1
                         │ *
┌──────────────┐  *   ┌──┴─────────────┐   *   ┌──────────────┐
│ dim_customer ├───┬──┤  fact_orders   ├───┬───┤ dim_seller   │
└──────────────┘   │  └────────────────┘   │   └──────────────┘
                   │                       │
                   │ *                   * │
              ┌────┴───────────────────────┴────┐
              │        fact_order_items         │
              └──────────────┬──────────────────┘
                             │ *
                             │ 1
                      ┌──────┴───────┐
                      │ dim_product  │
                      └──────────────┘
```

### Dimensions:
- `dim_customer`: `customer_key` (PK), `customer_id`, `customer_unique_id`, `city`, `state`.
- `dim_product`: `product_key` (PK), `product_id`, `category_english`, `weight_g`, `length_cm`.
- `dim_seller`: `seller_key` (PK), `seller_id`, `city`, `state`.
- `dim_date`: `date_key` (PK, `YYYYMMDD`), `full_date`, `day_of_week`, `month_number`, `quarter_number`, `year_number`, `is_weekend`, `is_brazilian_holiday`.
- `dim_geography`: `geography_key` (PK), `zip_code_prefix`, `city`, `state`, `latitude`, `longitude`, `region`.
- `dim_payment_type`: `payment_type_key` (PK), `payment_type_code`, `payment_type_name`, `is_credit_based`.

### Fact Tables:
- `fact_orders`: 1 row per order header. Grain: `order_id`. Measures: `delivery_duration_days`, `is_late_delivery`, `order_status`.
- `fact_order_items`: 1 row per line-item SKU. Grain: `(order_id, order_item_id)`. Measures: `price`, `freight_value`, `total_item_value`.
- `fact_payments`: 1 row per payment installment. Grain: `(order_id, payment_sequential)`. Measures: `payment_installments`, `payment_value`.
- `fact_reviews`: 1 row per CSAT review. Grain: `review_id`. Measures: `review_score` (1-5), `response_time_days`.

---

## 9. Python ETL Pipeline Engine

The data engineering engine is located in `etl/` and executes a robust 7-stage workflow:

1. **Extraction (`extractor.py`)**: Streams CSV files with chunked buffer management (`chunksize=50000`), validating file existence and calculating SHA-256 hashes.
2. **Profiling (`profiler.py`)**: Computes memory footprints, null counts, distinct cardinality, and inferred types.
3. **Cleaning (`cleaner.py`)**: Standardizes column names into snake_case, trims strings, corrects Portuguese spelling errors (`product_name_lenght` -> `product_name_length`), converts empty strings to `None`, and enforces primary key deduplication.
4. **Validation (`quality_engine.py`)**: Executes 5-pillar checks and writes corrupt rows into `data/rejected/`.
5. **Transformation (`transformer.py`)**: Generates surrogate keys, date integer keys, and Kimball star schema tables.
6. **Staging Load (`loader.py`)**: Inserts into `staging.*` tables.
7. **Warehouse Load (`loader.py`)**: Populates dimensions and fact tables atomically with transactional commit/rollback.

---

## 10. Automated Data Quality Engine (5 Pillars)

The Data Quality Engine computes a deterministic composite reliability score (0-100%):

$$\text{Composite Score} = \sum (\text{Pillar Score} \times \text{Weight})$$

| Pillar | Weight | Validation Scope |
|---|:---:|---|
| **Completeness** | 30% | Enforces 100% non-null primary keys and foreign keys; flags non-PK attributes exceeding 5% nulls. |
| **Uniqueness** | 20% | Detects duplicate natural keys across orders, customers, and products; quarantines duplicates. |
| **Validity** | 25% | Review scores bounded in $[1, 5]$; positive monetary amounts; valid Brazilian 2-letter state abbreviations; recognized payment type enums. |
| **Consistency** | 15% | Chronological integrity checks (e.g., `order_delivered_customer_date >= order_purchase_timestamp`). |
| **Referential Integrity** | 10% | Verifies all child foreign keys resolve to parent primary keys (`order_items` -> `orders`, `payments` -> `orders`, `orders` -> `customers`). |

---

## 11. FastAPI REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Kubernetes & Docker health check probe |
| `GET` | `/api/v1/health` | Versioned system health status |
| `GET` | `/api/v1/datasets` | List all 9 Olist datasets with size and SHA-256 hashes |
| `GET` | `/api/v1/datasets/{id}` | Retrieve schema contract, primary key, and staging table |
| `POST` | `/api/v1/datasets/upload` | Multipart CSV file upload with path traversal sanitization |
| `GET` | `/api/v1/datasets/{id}/preview` | Preview top 50 sample records |
| `GET` | `/api/v1/pipelines` | List historical ETL execution runs and metrics |
| `POST` | `/api/v1/pipelines/run` | Launch asynchronous 7-stage ETL pipeline (`202 Accepted`) |
| `GET` | `/api/v1/quality/summary` | Retrieve composite quality score and pillar category breakdowns |
| `GET` | `/api/v1/quality/checks` | Inspect all individual automated quality checks |
| `GET` | `/api/v1/quality/rejected` | View quarantined corrupt records and failure diagnostic strings |
| `GET` | `/api/v1/analytics/overview` | Executive KPI card metrics (Revenue, Orders, Customers, AOV, CSAT) |
| `GET` | `/api/v1/analytics/sales` | Time-series revenue and order volume trends (Daily / Monthly) |
| `GET` | `/api/v1/analytics/products` | Ranked product categories, revenue share, and Pareto distribution |
| `GET` | `/api/v1/analytics/customers` | Customer lifecycle metrics, repeat purchase rate, and RFM matrix |
| `GET` | `/api/v1/analytics/geography` | State-level orders, revenue, freight fees, and transit speeds |
| `GET` | `/api/v1/analytics/delivery` | Carrier turnaround latency and SLA delivery performance |
| `GET` | `/api/v1/kpis` | Complete KPI documentation catalog and formulas |
| `GET` | `/api/v1/monitoring/system-status`| Database pool statistics, latency, and active pipeline processes |
| `GET` | `/api/v1/reports/export` | Downloadable CSV, JSON, or PDF analytical report streams |

---

## 12. React 19 Frontend Application

The frontend UI is built using React 19, TypeScript 5.8, Vite 6, and Tailwind CSS, featuring an enterprise Dark/Light design system.

### 11 Functional Navigation Sections:
1. **Executive Overview (`/`)**: 6 KPI cards, multi-year revenue trends, and operational health badges.
2. **Data Sources (`/data-sources`)**: Registry of all 9 Olist CSV datasets with sizes and rows.
3. **Data Ingestion (`/data-ingestion`)**: Drag-and-drop file uploader with path traversal sanitization and size guards.
4. **ETL Pipeline (`/etl-pipeline`)**: Visual 6-stage execution stepper and async execution controls.
5. **3D Pipeline (`/pipeline-3d`)**: Three.js WebGL animated data pipeline with node inspection.
6. **Data Quality (`/data-quality`)**: 99.6% Grade A+ scorecard, 5 category scores, and quarantined records browser.
7. **Data Warehouse (`/data-warehouse`)**: Star-schema dimension and fact table dictionary.
8. **Business Analytics (`/analytics/*`)**: Dedicated deep-dives for Sales, Customers, Products, Geography, and Logistics.
9. **KPI Explorer (`/kpi-explorer`)**: Searchable metric definitions, formulas, and SQL snippets.
10. **Report Center (`/reports`)**: Report generator supporting PDF, CSV, and JSON downloads.
11. **Settings (`/settings`)**: Warehouse connection settings and data governance thresholds.

---

## 13. Interactive 3D WebGL Pipeline Visualizer

Built using **Three.js** and **React Three Fiber (R3F)** (`frontend/src/animations/data-pipeline-3d/`):
- **8 3D Architecture Nodes**: Raw Data $\rightarrow$ Extraction $\rightarrow$ Cleaning $\rightarrow$ Validation $\rightarrow$ PostgreSQL $\rightarrow$ SQL Transformation $\rightarrow$ KPI Analytics $\rightarrow$ Power BI.
- **Dynamic Particle Flow**: 60 instanced data particles flowing along a 3D Catmull-Rom spline.
- **Interactive Node Drawer**: Clicking any 3D node opens a glassmorphism overlay displaying records processed ($1,530,123$), processing duration, technology stack, and sub-steps.
- **Camera Controls**: Orbit drag-to-rotate, mouse-wheel zoom, reset view button, and pause/resume particle flow.
- **2D Vector Fallback**: Automatically degrades to a clean SVG flowchart if WebGL 2.0 is unavailable.

---

## 14. Google Gemini AI Insights Integration

The platform integrates with the **Google Gemini API** (`frontend/src/services/aiInsightsService.ts`):
- Analyzes current GMV, AOV, RFM customer retention rates, and carrier delivery turnaround times.
- Generates structured executive commentary:
  1. Executive Performance Summary.
  2. Growth Drivers & Key Anomalies (e.g., Black Friday 2017 volume spikes).
  3. Strategic Commercial Recommendations for merchandising and logistics teams.
- Seamlessly falls back to built-in analytical commentary if offline.

---

## 15. Power BI Reporting & DAX Library

A comprehensive reporting specification is located in `powerbi/` and `docs/powerbi/`:
- **Connection Guide**: Npgsql PostgreSQL configuration, DirectQuery vs. Import mode, and On-Premises Data Gateway setup.
- **DAX Measures**: Production measures for Total Net Revenue, Total Orders, Average Order Value, Repeat Customer Rate, On-Time Delivery Rate, and Year-over-Year Growth.
- **4-Page Visual Layout**:
  - Page 1: Executive Overview
  - Page 2: Sales Analytics
  - Page 3: Customer Intelligence & RFM
  - Page 4: Logistics & Operations

---

## 16. Security Hardening & Vulnerability Mitigation

- **SQL Injection Prevention**: 100% parameterized queries via SQLAlchemy `text()` with bound parameters.
- **Path Traversal Sanitization**: File uploads extract only the file basename (`Path(raw_name).name`) and verify path boundaries using `is_relative_to()`.
- **Upload Size Ceiling Guard**: Enforces an absolute 200 MB maximum threshold on multipart file uploads.
- **CORS Protection**: Explicitly whitelists authorized client origins, forbidding wildcard `*` permissions in production.
- **Secret Hygiene**: `.gitignore` strictly excludes `.env`, `node_modules`, and Python bytecode.

---

## 17. Performance Optimization & Database Indexing

- **PostgreSQL B-Tree Indexes**: Created across all surrogate keys, date keys, and high-frequency filter columns:
  - `idx_fact_orders_customer_key` on `warehouse.fact_orders(customer_key)`
  - `idx_fact_orders_purchase_date_key` on `warehouse.fact_orders(order_purchase_date_key)`
  - `idx_fact_order_items_product_key` on `warehouse.fact_order_items(product_key)`
  - `idx_fact_order_items_seller_key` on `warehouse.fact_order_items(seller_key)`
- **Chunked Extraction**: Large CSVs stream in 50,000-row chunks, preventing memory spikes.
- **Materialized Analytical Views**: Decouples dashboard analytical queries from raw fact table scans.
- **Three.js Resource Disposal**: WebGL geometries and particle buffers are automatically disposed upon unmounting to eliminate memory leaks.

---

## 18. Automated Testing Suite & Audit Results

Automated test execution via `tests/run_all_tests.py`:

```
============================================================
TEST EXECUTION AUDIT SUMMARY
============================================================
Total Tests Executed : 17
Passed               : 17 (100.0% SUCCESS)
Failures             : 0
Errors               : 0
Execution Time       : 0.663s
============================================================
```

Frontend compilation audit (`tsc -b && vite build`):
- **Modules Transformed**: 2,985 modules.
- **Compilation Status**: 0 Errors, clean production bundle.

---

## 19. Docker Containerization & Deployment Orchestration

The platform is orchestrated via `docker-compose.yml`:
```yaml
services:
  warehouse:
    image: postgres:16-alpine
    container_name: analytics_bi_warehouse
    ports: ["5432:5432"]
    volumes: [postgres_data:/var/lib/postgresql/data]
    healthcheck: pg_isready

  backend:
    build: { context: ., dockerfile: backend/Dockerfile }
    container_name: analytics_bi_backend
    ports: ["8000:8000"]
    depends_on: { warehouse: { condition: service_healthy } }

  frontend:
    build: { context: ./frontend, dockerfile: Dockerfile }
    container_name: analytics_bi_frontend
    ports: ["3000:80"]
    depends_on: { backend: { condition: service_healthy } }
```

---

## 20. Step-by-Step Installation & Local Quickstart

### Prerequisites:
- Python 3.11+
- Node.js 18+ or 20+
- PostgreSQL 16 or Docker Desktop

### Option A: Quickstart via Docker Compose (Recommended)
```bash
# 1. Clone repository
git clone https://github.com/your-username/analytics-bi-platform.git
cd analytics-bi-platform

# 2. Configure environment
cp .env.example .env

# 3. Build and launch all containers
docker compose up -d --build

# 4. Access the platforms:
# Frontend UI : http://localhost:3000
# Backend API : http://localhost:8000/docs
# PostgreSQL  : localhost:5432 (User: analytics_user, DB: analytics_warehouse)
```

### Option B: Local Development Setup

#### 1. Backend & ETL Setup
```bash
# Navigate to backend directory and install dependencies
cd backend
python -m pip install -r requirements.txt

# Start FastAPI backend server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 2. Frontend Web Application Setup
```bash
# Open a new terminal and navigate to frontend directory
cd frontend
npm install

# Start Vite development server
npm run dev
# Accessible at http://localhost:3000
```

#### 3. Run Automated Tests
```bash
# From project root
python tests/run_all_tests.py
```

---

## 21. Demonstration Walkthrough & End-to-End User Flow

1. **Open the Web Application**: Navigate to `http://localhost:3000` to view the Executive Overview with real-time KPI scorecards.
2. **Review Data Sources**: Navigate to `/data-sources` to verify the 9 registered Olist CSV datasets.
3. **Inspect Interactive 3D Pipeline**: Navigate to `/pipeline-3d` to rotate the 3D pipeline spline, inspect nodes, and toggle camera controls.
4. **Trigger the ETL Pipeline**: Navigate to `/etl-pipeline` and click **"Run Full Pipeline"** to trigger the 6-stage async pipeline.
5. **Inspect Data Quality**: Navigate to `/data-quality` to explore the 99.6% Grade A+ scorecard and inspect quarantined records.
6. **Analyze Commercial Performance**: Explore `/analytics/sales`, `/analytics/customers` (RFM matrix), and `/analytics/geography`.
7. **Generate AI Commentary**: Click **"Generate AI Insights"** to receive automated Gemini executive analysis.
8. **Export Reports**: Navigate to `/reports` and download CSV, JSON, or PDF dossier reports.

---

## 22. Authors & Acknowledgements

- **Lead Engineer & Architect**: Senior Analytics Engineer & Full-Stack Developer
- **Dataset**: Olist Public Brazilian E-Commerce Dataset (Kaggle)
- **Built With**: React, TypeScript, FastAPI, PostgreSQL, Three.js, Recharts, and Google Gemini

---

## 23. License

This project is licensed under the **MIT License** — feel free to use, modify, and distribute for commercial or academic reporting.
