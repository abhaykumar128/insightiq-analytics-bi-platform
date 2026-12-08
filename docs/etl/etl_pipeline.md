# ETL Pipeline & Data Quality Engine Documentation

## 1. Architectural Overview

The **Analytics Engineering Platform ETL Engine** converts raw Olist CSV datasets into structured staging tables and enforces automated data reliability standards before loading into the PostgreSQL dimensional warehouse.

### Pipeline Stages
```text
┌───────────┐     ┌──────────────┐     ┌─────────────┐     ┌────────────┐
│ Raw Files │ ──> │ 1. Extraction │ ──> │ 2. Profiling │ ──> │ 3. Cleaning │
└───────────┘     └──────────────┘     └─────────────┘     └────────────┘
                                                                  │
┌─────────────────────────┐     ┌───────────────────┐             ▼
│ 6. PostgreSQL Staging   │ <── │ 5. Transformation │ <── ┌───────────────┐
│ & Monitoring Quarantine │     │    & Audit Stamp  │     │ 4. Validation │
└─────────────────────────┘     └───────────────────┘     │   (Quality)   │
                                                          └───────────────┘
```

---

## 2. Module Directory Layout

```
etl/
├── ingestion/
│   ├── __init__.py
│   └── extractor.py             # CSV reader, schema check, SHA-256 checksums, chunking
├── profiling/
│   ├── __init__.py
│   └── profiler.py              # Null distributions, cardinality, and memory statistics
├── cleaning/
│   ├── __init__.py
│   └── cleaner.py               # Whitespace stripping, date/numeric casting, PK quarantine
├── transformation/
│   ├── __init__.py
│   └── transformer.py           # Text standardization, UTC timestamps, audit enrichment
├── validation/
│   ├── __init__.py
│   └── quality_engine.py        # 5-category data quality assertions & weighted scoring
├── loading/
│   ├── __init__.py
│   └── loader.py                # Transactional staging bulk loader & rejected row logger
├── monitoring/
│   ├── __init__.py
│   └── tracker.py               # Unique run IDs (UUID), runtime logs, and execution summaries
├── tests/                       # Pytest unit tests
│   ├── __init__.py
│   ├── conftest.py              # Synthetic isolated test DataFrames
│   ├── test_extraction_cleaning.py
│   └── test_data_quality.py     # Tests for all 5 quality categories
├── config.py                    # Dataset registry and schema contracts
└── pipeline.py                  # Unified CLI orchestrator
```

---

## 3. Data Quality Engine & Scoring Model

The automated quality engine evaluates datasets against five weighted categories:

| Category | Default Weight | Key Assertion Rules |
| :--- | :---: | :--- |
| **Completeness** | **30%** | Zero null primary identifiers (`customer_id`, `order_id`, etc.); required attributes null threshold (<10%). |
| **Uniqueness** | **20%** | Deduplication on composite natural keys; zero duplicate orders or line items. |
| **Validity** | **25%** | Positive pricing and freight values ($\ge 0$); review scores in range 1–5; valid payment type enums. |
| **Consistency** | **15%** | Chronological timeline logic: customer delivery date must be on or after purchase date; 2-letter state codes. |
| **Referential Integrity** | **10%** | Foreign key referential checks: orders link to valid customers; order items link to orders and products. |

### Scoring Formula
$$\text{Category Score} = \frac{\sum \text{Applicable Check Scores}}{N_{\text{checks}}}$$
$$\text{Overall Score} = \sum_{c \in \text{Applicable}} \text{Category Score}_c \times \frac{\text{Weight}_c}{\sum \text{Applicable Weights}}$$

> Checks marked `NOT_APPLICABLE` (e.g. referential checks on isolated runs) are automatically excluded from scoring without applying penalties.

---

## 4. CLI Execution Commands

The pipeline entrypoint is `etl/pipeline.py`:

```bash
# 1. Full pipeline execution across all 9 Olist datasets in dependency order
python -m etl.pipeline --mode full

# 2. Process an individual dataset
python -m etl.pipeline --mode dataset --dataset orders

# 3. Validation-only mode (generates JSON/CSV reports without database writes)
python -m etl.pipeline --mode validate

# 4. Safe reprocessing (forces full refresh even if checksum matches)
python -m etl.pipeline --mode reprocess
```

Quality reports are automatically generated and saved to `reports/data_quality/` as both JSON and CSV files.
