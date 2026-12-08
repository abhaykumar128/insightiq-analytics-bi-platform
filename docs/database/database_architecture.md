# Database Architecture Specification

## Database: `analytics_warehouse` (PostgreSQL 16)

---

## 1. Executive Summary & Logical Schemas

The database architecture is designed according to the Kimball Dimensional Modeling methodology and modern Analytics Engineering principles. It is divided into five logical schemas with strict separation of concerns:

| Schema | Purpose | Retention / Mutability |
| :--- | :--- | :--- |
| **`raw`** | External foreign tables, object store mounts, or raw JSON landing tables. | Append-only / Transient |
| **`staging`** | Cleaned, typed, deduplicated tables reflecting source files with ingestion audit columns. | Truncate-and-load / Idempotent Upsert |
| **`warehouse`** | Core Kimball dimensional model comprising conformed dimensions and granular fact tables. | Persistent / Historical (SCD 1 & 2) |
| **`analytics`** | Semantic layer of pre-aggregated reporting views, cohort calculations, and marts. | Dynamic / Materialized Views |
| **`monitoring`** | Operational observability tracking pipeline runs, structured logs, assertions, and rejected records. | Persistent Audit Trail |

---

## 2. Fact Table Grains & Anti-Double-Counting Rules

### The Multi-Granularity Challenge in E-Commerce
A frequent pitfall in e-commerce reporting occurs when joining tables across different granularities:
- An order can contain **multiple items** (e.g. 3 products).
- An order can be settled using **multiple payment tenders** (e.g. 1 voucher + 1 credit card split).
- An order can receive **multiple review updates**.

If a naive query joins `fact_orders`, `fact_order_items`, and `fact_payments` directly:
$$\text{Row Count} = \text{Items Count} \times \text{Payments Count}$$
For 3 items and 2 payments, 6 rows are produced. Summing `payment_value` or `price` results in massive revenue inflation!

### Architectural Solution
1. **Grain Definition**:
   - `warehouse.fact_orders`: **Grain = 1 row per `order_id`**. Contains consolidated additive measures (`order_item_count`, `total_order_value`, `total_freight_value`). Order-level revenue, customer counts, and delivery metrics query this table alone without joins to line items.
   - `warehouse.fact_order_items`: **Grain = 1 row per (`order_id`, `order_item_id`)**. Captures product SKUs, seller fulfillment, unit prices, and individual freight charges.
   - `warehouse.fact_payments`: **Grain = 1 row per (`order_id`, `payment_sequential`)**. Captures tender instruments, installment plans, and transaction values.
   - `warehouse.fact_reviews`: **Grain = 1 row per (`review_id`, `order_id`)**. Captures CSAT ratings, submission timestamps, and feedback text.

2. **Safe Query Patterns**:
   When joining item-level dimensions (e.g. Product Category) with payments, aggregations must be computed in independent Common Table Expressions (CTEs) before joining:

```sql
-- Safe Pattern: Anti-Double-Counting Aggregation
WITH item_summary AS (
    SELECT 
        order_id,
        SUM(price) AS item_total_price,
        SUM(freight_value) AS item_total_freight
    FROM warehouse.fact_order_items
    GROUP BY order_id
),
payment_summary AS (
    SELECT 
        order_id,
        SUM(payment_value) AS payment_total_value
    FROM warehouse.fact_payments
    GROUP BY order_id
)
SELECT 
    fo.order_id,
    fo.order_status,
    fo.total_order_value,
    i.item_total_price,
    p.payment_total_value
FROM warehouse.fact_orders fo
LEFT JOIN item_summary i ON fo.order_id = i.order_id
LEFT JOIN payment_summary p ON fo.order_id = p.order_id;
```

---

## 3. Slowly Changing Dimension (SCD) Strategy

| Dimension | Natural Identifier | Recommended Strategy | Justification |
| :--- | :--- | :--- | :--- |
| **`dim_customer`** | `customer_unique_id` | **SCD Type 2** | In the Olist dataset, `customer_id` is generated anew per order, while `customer_unique_id` identifies the customer across repeat purchases. When a customer changes address (city, state, zip code), SCD Type 2 preserves historical location at the time of purchase, preventing historical cohort distortions. Tracks `version`, `is_current`, `valid_from`, and `valid_to`. |
| **`dim_product`** | `product_id` | **SCD Type 1 (with Type 2 capability)** | Product catalog attributes (weight, dimensions, English category translations) represent physical specifications or translations. Corrections should overwrite past values (SCD Type 1). If brand or category taxonomy undergoes re-classification, SCD Type 2 fields are in place. |
| **`dim_seller`** | `seller_id` | **SCD Type 2** | Seller relocations across states or zip prefixes directly impact historical freight charges and transit times. Tracking historical relocations with SCD Type 2 ensures logistics and freight benchmarking remain accurate relative to the order date. |

---

## 4. Performance Indexing Strategy

1. **Foreign Key Performance**: Every foreign key in fact tables has a corresponding B-tree index to guarantee fast hash and merge joins with conformed dimensions.
2. **Partial Indexes**:
   - `idx_fact_orders_on_time`: Filtered index `WHERE is_delivered_on_time IS NOT NULL` for instant delivery SLA reporting.
   - `idx_dim_customer_current`: Filtered index `WHERE is_current = TRUE` for lightning-fast lookups of active customer records without scanning historical versions.
3. **Composite Date & Filter Indexes**:
   - `(order_status, purchase_date_key)` on `fact_orders` allows composite range scans when dashboards filter for delivered orders within a specific date range.
   - `(product_key, seller_key)` on `fact_order_items` for seller product catalog analytics.

---

## 5. Migration Execution Guide

Migrations are numbered chronologically in `database/migrations/`:
- `001_create_schemas.sql`: Schemas (`raw`, `staging`, `warehouse`, `analytics`, `monitoring`)
- `002_create_staging_tables.sql`: 9 Staging tables with ingestion metadata
- `003_create_dimensions.sql`: Conformed dimensions (`dim_date`, `dim_geography`, `dim_payment_type`, `dim_customer`, `dim_seller`, `dim_product`)
- `004_create_facts.sql`: 4 Fact tables with primary keys, foreign keys, and stored computed columns
- `005_create_indexes.sql`: Reporting, join, and partial indexes
- `006_create_monitoring_tables.sql`: Pipeline runs, logs, assertions, rejected records, dataset registry
- `007_create_analytics_views.sql`: Semantic reporting views in schema `analytics`

### Running Migrations via Docker
```bash
docker compose up -d warehouse
```
PostgreSQL automatically executes all `.sql` files in `database/migrations/` sequentially during container initialization.

### Running Migrations via psql
```bash
psql -h localhost -U analytics_user -d analytics_warehouse -f database/init_db.sql
```
