# End-to-End System Architecture Specification

**Project**: Analytics Intelligence & BI Reporting Platform (`analytics-bi-platform`)  
**Architecture Style**: Decoupled Modern Data Stack (MDS) / Kimball Dimensional Warehouse  
**Version**: 1.0.0 Production  

---

## 1. High-Level Architecture Overview

The **Analytics Intelligence Platform** is an enterprise data engineering and business intelligence solution designed to ingest, cleanse, validate, warehouse, and report on the Brazilian E-Commerce public dataset (Olist).

```mermaid
flowchart TD
    subgraph Data Sources [Data Sources]
        CSVs["9 Olist CSV Datasets\n(~1.5M Records)"]
        Upload["Multipart File Upload\nFastAPI Stream"]
    end

    subgraph Data Engineering [Data Engineering & ETL]
        Extractor["DataExtractor\nChunked CSV Streaming"]
        Profiler["DataProfiler\nStatistical Inference"]
        Cleaner["DataCleaner\nSanitization & Portuguese Normalization"]
        Engine["DataQualityEngine\n5 Categories (Completeness, Uniqueness, Validity, Consistency, Referential)"]
        Quarantine["Rejected Records\nQuarantine Storage"]
        Loader["WarehouseLoader\nPostgreSQL Staging"]
    end

    subgraph PostgreSQL Warehouse [PostgreSQL 16 Analytics Warehouse]
        RawSchema["raw\nExternal CSV references"]
        StagingSchema["staging\n9 Cleaned Staging Tables"]
        WarehouseSchema["warehouse\nKimball Star Schema\n6 Dimensions & 4 Facts"]
        AnalyticsSchema["analytics\nPre-aggregated Materialized Views & KPI Marts"]
        MonitoringSchema["monitoring\nBatch Execution Runs, Logs & Quality Audits"]
    end

    subgraph Application & Presentation [Application & BI Presentation Layer]
        API["FastAPI 0.110 Async REST API\n(Asyncpg / SQLAlchemy 2.0)"]
        Frontend["React 19 / TypeScript 5.8 / Tailwind CSS\nInteractive 3D Three.js Pipeline & Recharts"]
        PowerBI["Power BI Reporting Model\nDirectQuery / Import via PostgreSQL Npgsql"]
        Gemini["Google Gemini API\nAutomated AI Commentary & Recommendations"]
    end

    CSVs --> Extractor
    Upload --> Extractor
    Extractor --> Profiler --> Cleaner --> Engine
    Engine -- "Valid Records" --> Loader --> StagingSchema
    Engine -- "Rejected / Corrupt" --> Quarantine
    StagingSchema --> WarehouseSchema --> AnalyticsSchema
    Loader --> MonitoringSchema
    AnalyticsSchema --> API
    MonitoringSchema --> API
    WarehouseSchema --> PowerBI
    AnalyticsSchema --> PowerBI
    API --> Frontend
    Frontend --> Gemini
```

---

## 2. Component Taxonomy

### 2.1 Storage & Data Tier (PostgreSQL 16)
- **Logical Schemas**:
  1. `raw`: External and temporary dataset staging boundaries.
  2. `staging`: 9 1-to-1 operational staging tables with standardized snake_case naming and parsed timestamps.
  3. `warehouse`: Kimball Star Schema with surrogate keys (`BIGSERIAL`), natural keys, surrogate date dimensions (`YYYYMMDD`), and referential integrity constraints.
  4. `analytics`: Denormalized reporting views and materialized metric marts.
  5. `monitoring`: Audit logs, execution duration, row counts, and data quality scores.

### 2.2 Data Pipeline Tier (Python & Pandas)
- Modular pipeline engine located in `etl/`:
  - `extractor.py`: Safely extracts data from raw files using chunks.
  - `profiler.py`: Analyzes column nullability, distinctness, and inferred types.
  - `cleaner.py`: Standardizes casing, removes trailing whitespace, and fixes schema typos (e.g., Portuguese length spelling).
  - `validation/quality_engine.py`: Computes weighted composite quality scores (Completeness: 30%, Uniqueness: 20%, Validity: 25%, Consistency: 15%, Referential Integrity: 10%).
  - `transformation/transformer.py`: Generates surrogate keys, date dimension lookups, and Kimball fact/dimension entities.
  - `loader/loader.py`: Atomic database transactions into PostgreSQL.

### 2.3 Application & API Tier (FastAPI)
- High-performance asynchronous API located in `backend/app/`:
  - Dynamic route handlers for datasets, pipelines, quality scores, KPI exploration, system monitoring, and streaming report exports.
  - Dual operational mode: Real PostgreSQL connection via `asyncpg` or resilient offline fallback mode for standalone demonstrations.

### 2.4 Presentation Tier (React 19 + TypeScript)
- Enterprise dark/light UI located in `frontend/src/`:
  - 11 dedicated functional navigation sections.
  - Interactive 3D WebGL pipeline scene utilizing Three.js and React Three Fiber with 60 animated spline particles and WebGL fallback.
  - Recharts analytical visualizations.
  - Embedded Gemini API integration for automated executive commentary.

---

## 3. Network and Security Boundaries

1. **Isolation**: Internal database and backend containers communicate over a private Docker network (`analytics_network`).
2. **Reverse Proxying**: Nginx acts as a reverse proxy routing `/api/` requests to the FastAPI backend while serving the static Single Page Application (SPA).
3. **CORS Hardening**: Strict allowed origins restrict API calls to authorized frontend domains.
4. **Input Sanitization**: Multipart file uploads are restricted to `.csv` format and sanitized against directory traversal attacks.
