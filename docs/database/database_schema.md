# PostgreSQL Database Schema & Dimensional Data Dictionary

**Database Name**: `analytics_warehouse`  
**Database Engine**: PostgreSQL 16  
**Architecture**: 5 Logical Schemas (Raw, Staging, Warehouse, Analytics, Monitoring)  

---

## 1. Schema Architecture Overview

```
analytics_warehouse
├── raw           (External unmanaged staging boundaries)
├── staging       (9 Type-sanitized operational landing tables)
├── warehouse     (Kimball Star Schema: 6 Dimensions + 4 Facts)
├── analytics     (Business KPI views and materialized reporting marts)
└── monitoring    (ETL pipeline logs, batch execution runs, and quality audit trails)
```

---

## 2. Staging Layer (`staging`)

| Table Name | Source Dataset | Primary Key | Description |
|---|---|---|---|
| `stg_customers` | `olist_customers_dataset.csv` | `customer_id` | Unique order customer references with zip and city |
| `stg_orders` | `olist_orders_dataset.csv` | `order_id` | Header order lifecycle, timestamps, and status |
| `stg_order_items` | `olist_order_items_dataset.csv` | `(order_id, order_item_id)` | Line-item SKU, price, freight, and seller references |
| `stg_products` | `olist_products_dataset.csv` | `product_id` | Product attributes, physical dimensions, and categories |
| `stg_sellers` | `olist_sellers_dataset.csv` | `seller_id` | Merchant locations, zip codes, and city metadata |
| `stg_payments` | `olist_order_payments_dataset.csv` | `(order_id, payment_sequential)` | Payment methods, installments, and transaction values |
| `stg_reviews` | `olist_order_reviews_dataset.csv` | `review_id` | Customer CSAT review scores (1-5), timestamps, comments |
| `stg_geolocation` | `olist_geolocation_dataset.csv` | Surrogate PK | Brazilian postal codes, latitudes, and longitudes |
| `stg_category_translation` | `product_category_name_translation.csv` | `product_category_name` | Portuguese to English category mappings |

---

## 3. Warehouse Dimensional Layer (`warehouse`)

### Dimensions

#### `dim_customer`
- **Surrogate Key**: `customer_key BIGSERIAL PRIMARY KEY`
- **Natural Key**: `customer_id VARCHAR(50) UNIQUE NOT NULL`
- **Attributes**: `customer_unique_id`, `zip_code_prefix`, `city`, `state`

#### `dim_product`
- **Surrogate Key**: `product_key BIGSERIAL PRIMARY KEY`
- **Natural Key**: `product_id VARCHAR(50) UNIQUE NOT NULL`
- **Attributes**: `category_name_portuguese`, `category_name_english`, `name_length`, `description_length`, `photos_qty`, `weight_g`, `length_cm`, `height_cm`, `width_cm`

#### `dim_seller`
- **Surrogate Key**: `seller_key BIGSERIAL PRIMARY KEY`
- **Natural Key**: `seller_id VARCHAR(50) UNIQUE NOT NULL`
- **Attributes**: `zip_code_prefix`, `city`, `state`

#### `dim_date`
- **Surrogate Key**: `date_key INTEGER PRIMARY KEY` (Format: `YYYYMMDD`, e.g., `20230115`)
- **Attributes**: `full_date DATE NOT NULL`, `day_of_week`, `day_name`, `day_of_month`, `day_of_year`, `week_of_year`, `month_number`, `month_name`, `quarter_number`, `year_number`, `is_weekend`, `is_brazilian_holiday`

#### `dim_geography`
- **Surrogate Key**: `geography_key BIGSERIAL PRIMARY KEY`
- **Attributes**: `zip_code_prefix VARCHAR(10) NOT NULL`, `city VARCHAR(100)`, `state VARCHAR(2)`, `latitude NUMERIC(10, 6)`, `longitude NUMERIC(10, 6)`, `region VARCHAR(50)`

#### `dim_payment_type`
- **Surrogate Key**: `payment_type_key BIGSERIAL PRIMARY KEY`
- **Attributes**: `payment_type_code VARCHAR(30) UNIQUE NOT NULL`, `payment_type_name VARCHAR(50)`, `is_credit_based BOOLEAN`

---

### Fact Tables

#### `fact_orders` (Order Header Grain)
- **Grain**: Exactly 1 row per purchase order.
- **Surrogate PK**: `order_key BIGSERIAL PRIMARY KEY`
- **Degenerate Dimension**: `order_id VARCHAR(50) UNIQUE NOT NULL`
- **Foreign Keys**:
  - `customer_key REFERENCES dim_customer(customer_key)`
  - `order_purchase_date_key REFERENCES dim_date(date_key)`
  - `order_approved_date_key REFERENCES dim_date(date_key)`
  - `order_delivered_carrier_date_key REFERENCES dim_date(date_key)`
  - `order_delivered_customer_date_key REFERENCES dim_date(date_key)`
  - `order_estimated_delivery_date_key REFERENCES dim_date(date_key)`
- **Measures**: `delivery_duration_days`, `carrier_transit_days`, `delivery_delay_days`, `is_late_delivery BOOLEAN`, `order_status VARCHAR(30)`

#### `fact_order_items` (Line Item Grain)
- **Grain**: Exactly 1 row per order SKU item.
- **Surrogate PK**: `order_item_key BIGSERIAL PRIMARY KEY`
- **Foreign Keys**:
  - `order_key REFERENCES fact_orders(order_key)`
  - `product_key REFERENCES dim_product(product_key)`
  - `seller_key REFERENCES dim_seller(seller_key)`
  - `shipping_limit_date_key REFERENCES dim_date(date_key)`
- **Measures**: `price NUMERIC(12, 2)`, `freight_value NUMERIC(12, 2)`, `total_item_value NUMERIC(12, 2)`

#### `fact_payments` (Payment Transaction Grain)
- **Grain**: Exactly 1 row per payment installment transaction.
- **Foreign Keys**: `order_key REFERENCES fact_orders(order_key)`, `payment_type_key REFERENCES dim_payment_type(payment_type_key)`
- **Measures**: `payment_installments INT`, `payment_value NUMERIC(12, 2)`

#### `fact_reviews` (CSAT Review Grain)
- **Grain**: Exactly 1 row per customer review submission.
- **Foreign Keys**: `order_key REFERENCES fact_orders(order_key)`, `review_creation_date_key REFERENCES dim_date(date_key)`
- **Measures**: `review_score INT` (1-5), `response_time_days NUMERIC(6, 2)`

---

## 4. Analytics Layer Views (`analytics`)

1. `analytics.kpi_executive_summary`: Top-line enterprise metrics (Net Revenue, Total Orders, Total Customers, AOV, Carrier SLAs).
2. `analytics.kpi_sales_daily`: Daily time-series of orders, revenue, and average basket sizes.
3. `analytics.kpi_sales_monthly`: Monthly trends and month-over-month growth.
4. `analytics.kpi_product_performance`: Product category revenue contributions, unit volumes, and ranking.
5. `analytics.kpi_customer_rfm`: Recency, Frequency, and Monetary customer segmentation matrix.
6. `analytics.kpi_geographic_performance`: State-by-state order volumes, freight rates, and delivery speeds.
7. `analytics.kpi_delivery_performance`: Carrier on-time percentage, delay distributions, and turnaround times.
8. `analytics.kpi_payment_methods`: Revenue and volume distribution by tender type.
9. `analytics.kpi_review_csat`: Customer satisfaction distribution and rating averages across categories.

---

## 5. Monitoring Layer (`monitoring`)

1. `pipeline_runs`: Execution run UUID, pipeline name, start/end timestamps, total duration, records extracted/loaded/rejected, and execution status (`COMPLETED`, `FAILED`).
2. `pipeline_logs`: Structured logs tagged by run ID, log level (`INFO`, `WARNING`, `ERROR`), component, and message.
3. `data_quality_results`: Category scores, individual check statuses (`PASSED`, `FAILED`), and diagnostic failure counts.
4. `rejected_records`: Audit log of quarantined records with rejection reasons and source tables.
