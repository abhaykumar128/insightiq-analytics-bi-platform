# Data Warehouse Entity-Relationship Diagram (ERD)

This document provides the visual data model and entity-relationship specifications for the **Analytics Engineering & Business Intelligence Reporting Platform** (`analytics_warehouse`).

---

## 1. Dimensional Model (Star Schema)

The core analytical model is organized as a Kimball-style star schema in the `warehouse` schema.

```mermaid
erDiagram
    dim_customer ||--o{ fact_orders : "places"
    dim_customer ||--o{ fact_order_items : "purchases"
    dim_customer ||--o{ fact_payments : "funds"
    dim_customer ||--o{ fact_reviews : "submits"
    
    dim_geography ||--o{ dim_customer : "locates"
    dim_geography ||--o{ dim_seller : "locates"
    
    dim_product ||--o{ fact_order_items : "itemized in"
    dim_seller ||--o{ fact_order_items : "fulfills"
    
    dim_payment_type ||--o{ fact_payments : "specifies tender"
    
    dim_date ||--o{ fact_orders : "purchase date"
    dim_date ||--o{ fact_orders : "delivery date"
    dim_date ||--o{ fact_order_items : "shipping limit date"
    dim_date ||--o{ fact_payments : "payment date"
    dim_date ||--o{ fact_reviews : "review date"
    
    fact_orders ||--|{ fact_order_items : "contains"
    fact_orders ||--|{ fact_payments : "settled by"
    fact_orders ||--o{ fact_reviews : "evaluated by"

    dim_customer {
        bigint customer_key PK
        varchar customer_id
        varchar customer_unique_id
        bigint geography_key FK
        varchar customer_city
        varchar customer_state
        boolean is_current
        int version
    }

    dim_product {
        bigint product_key PK
        varchar product_id
        varchar product_category_name
        varchar product_category_name_english
        numeric weight_g
        boolean is_current
    }

    dim_seller {
        bigint seller_key PK
        varchar seller_id
        bigint geography_key FK
        varchar seller_city
        varchar seller_state
        boolean is_current
    }

    dim_geography {
        bigint geography_key PK
        varchar zip_code_prefix
        varchar city
        varchar state
        numeric latitude
        numeric longitude
    }

    dim_date {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        varchar month_name
        int day
        varchar day_name
        boolean is_weekend
    }

    dim_payment_type {
        int payment_type_key PK
        varchar payment_type
        varchar payment_type_name
        boolean is_cash_equivalent
    }

    fact_orders {
        bigint order_fact_key PK
        varchar order_id UK
        bigint customer_key FK
        int purchase_date_key FK
        int delivered_customer_date_key FK
        varchar order_status
        int order_item_count
        numeric total_order_value
        numeric total_freight_value
        numeric delivery_duration_days
        boolean is_delivered_on_time
    }

    fact_order_items {
        bigint order_item_fact_key PK
        varchar order_id
        int order_item_id
        bigint order_fact_key FK
        bigint product_key FK
        bigint seller_key FK
        bigint customer_key FK
        numeric price
        numeric freight_value
        numeric total_item_value
    }

    fact_payments {
        bigint payment_fact_key PK
        varchar order_id
        int payment_sequential
        bigint order_fact_key FK
        bigint customer_key FK
        int payment_type_key FK
        int payment_installments
        numeric payment_value
    }

    fact_reviews {
        bigint review_fact_key PK
        varchar review_id
        varchar order_id
        bigint order_fact_key FK
        bigint customer_key FK
        int review_score
        numeric review_response_time_hours
        boolean has_comment_message
    }
```

---

## 2. Pipeline Monitoring & Observability Schema

The `monitoring` schema tracks pipeline health, data quality contracts, and execution history.

```mermaid
erDiagram
    pipeline_runs ||--o{ pipeline_logs : "emits"
    pipeline_runs ||--o{ data_quality_results : "produces"
    pipeline_runs ||--o{ rejected_records : "quarantines"

    pipeline_runs {
        uuid run_id PK
        varchar pipeline_name
        varchar status
        timestamp start_time
        timestamp end_time
        numeric duration_seconds
        int records_extracted
        int records_loaded
        int records_rejected
    }

    pipeline_logs {
        bigint log_id PK
        uuid run_id FK
        timestamp timestamp
        varchar log_level
        varchar component
        text message
    }

    data_quality_results {
        bigint check_id PK
        uuid run_id FK
        varchar target_table
        varchar check_name
        varchar check_type
        varchar status
        int failed_records_count
    }

    rejected_records {
        bigint rejection_id PK
        uuid run_id FK
        varchar source_table
        varchar rejection_reason
        jsonb raw_record
        timestamp rejected_at
    }

    dataset_registry {
        bigint dataset_id PK
        varchar dataset_name UK
        varchar source_path
        varchar file_format
        jsonb expected_columns
        bigint total_records_ingested
    }
```
