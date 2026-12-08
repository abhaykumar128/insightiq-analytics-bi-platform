# ETL Pipeline Architecture & Data Engineering Specification

**Project**: Analytics Intelligence & BI Reporting Platform (`analytics-bi-platform`)  
**Data Engine**: Python 3.13 / Pandas 2.2 / SQLAlchemy 2.0  
**Target Database**: PostgreSQL 16 Warehouse  

---

## 1. Pipeline Execution Flow

The ETL engine transforms raw Olist Brazilian E-Commerce CSV files into a structured Kimball dimensional warehouse through 7 sequential phases:

```mermaid
flowchart LR
    A["Raw CSV Files\n(data/raw/)"] --> B["1. Extraction\n(DataExtractor)"]
    B --> C["2. Profiling\n(DataProfiler)"]
    C --> D["3. Cleaning\n(DataCleaner)"]
    D --> E["4. 5-Pillar Validation\n(DataQualityEngine)"]
    E -- "Passed" --> F["5. Transformation\n(DataTransformer)"]
    E -- "Failed / Corrupt" --> Q["Quarantine Sink\n(data/rejected/)"]
    F --> G["6. Staging Load\n(PostgreSQL staging.*)"]
    G --> H["7. Star Schema Load\n(PostgreSQL warehouse.*)"]
```

---

## 2. Phase-by-Phase Technical Breakdown

### Phase 1: Ingestion & Extraction (`etl/extraction/extractor.py`)
- **Fault-Tolerant File Scanning**: Scans `data/raw/` for 9 expected Olist datasets. Missing files trigger descriptive warnings and skipped stages without halting the entire pipeline.
- **Chunked Processing**: Large datasets (`order_items`, `geolocation`) are extracted in configurable memory-bounded chunks (default 50,000 rows) using `pandas.read_csv(chunksize=...)`.
- **Metadata Registration**: Computes SHA-256 checksums, uncompressed byte sizes, and column contracts.

### Phase 2: Profiling (`etl/profiling/profiler.py`)
- Analyzes dataset completeness, nullability fractions, distinct value cardinality, and memory footprint.
- Infers SQL-compatible data types for dynamic staging table mapping.

### Phase 3: Data Cleaning (`etl/cleaning/cleaner.py`)
- **Column Standardization**: Converts headers to snake_case, trims leading/trailing spaces, and fixes typos (e.g., `product_name_lenght` -> `product_name_length`).
- **String Sanitization**: Trims whitespace across all string/object series and replaces sentinel representations (`"nan"`, `"null"`, `""`) with `None`.
- **Deduplication**: Drops exact duplicates and enforces primary key uniqueness. Quarantines duplicate entries.
- **Date Normalization**: Parses ISO-8601 timestamps and standard Brazilian date strings into UTC `datetime` objects.

### Phase 4: Data Quality Engine (`etl/validation/quality_engine.py`)
Evaluates 5 standardized quality pillars before warehouse loading:
1. **Completeness (Weight: 30%)**: Null checks across mandatory foreign keys and non-nullable attributes.
2. **Uniqueness (Weight: 20%)**: Primary key uniqueness verification.
3. **Validity (Weight: 25%)**: Review scores bounded within $[1, 5]$, non-negative price/freight values, valid Brazilian 2-letter state abbreviations, and payment method enums.
4. **Consistency (Weight: 15%)**: Chronological integrity checks (e.g., `order_delivered_customer_date >= order_purchase_timestamp`).
5. **Referential Integrity (Weight: 10%)**: Foreign key parent-child checks between `order_items` -> `orders`, `payments` -> `orders`, `orders` -> `customers`.

### Phase 5: Dimensional Transformation (`etl/transformation/transformer.py`)
- Generates Kimball Star Schema entities:
  - **Surrogate Keys**: Deterministic surrogate hashing/enumeration for `dim_customer`, `dim_product`, `dim_seller`, `dim_geography`, `dim_payment_type`.
  - **Date Dimension**: Generates integer surrogate date keys in `YYYYMMDD` format (`20230115`) alongside day of week, quarter, month name, and Brazilian national holiday indicators.
  - **Grain Enforcement**: Enforces header grain for `fact_orders` (1 row per order) and line-item grain for `fact_order_items` (1 row per order line item).

### Phase 6 & 7: Loading (`etl/loader/loader.py`)
- **Staging Loading**: Uses PostgreSQL `COPY` or batched `INSERT` statements with `ON CONFLICT DO UPDATE` into `staging.*`.
- **Warehouse Loading**: Populates dimensions first, resolves foreign surrogate keys, and populates fact tables.
- **Transactional Atomicity**: Wraps table loads inside database transactions to prevent partial writes.

---

## 3. Rejected Records Quarantine

Records failing primary key constraints or schema contracts are written to `data/rejected/{dataset}_rejected.csv`. Each quarantined row is augmented with audit metadata:
- `_rejection_reason`: Explicit diagnostic explanation (e.g., `"Null or empty primary key in ['customer_id']"`).
- `_source_table`: Target operational table.
- `_rejection_timestamp`: ISO-8601 UTC timestamp of failure.
