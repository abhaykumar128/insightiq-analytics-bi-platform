# Dimensional Modeling & SQL Transformations Specification

## Overview

This document specifies the transformation architecture converting raw staging tables into the dimensional enterprise warehouse (`warehouse` schema) and semantic reporting views (`analytics` schema) for the Olist Brazilian E-Commerce dataset.

---

## 1. Dimensional Model & Grain Architecture

The dimensional model adheres to Kimball Star Schema methodology:

| Table | Type | Exact Grain | Natural Key | Surrogate Key | SCD Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`dim_customer`** | Conformed Dimension | 1 row per customer version | `customer_id` | `customer_key` (BIGINT) | **SCD Type 2** (`is_current`, `valid_from`, `valid_to`, `version`) |
| **`dim_product`** | Conformed Dimension | 1 row per product SKU | `product_id` | `product_key` (BIGINT) | **SCD Type 1** (Physical dimensions & English translations) |
| **`dim_seller`** | Conformed Dimension | 1 row per merchant version | `seller_id` | `seller_key` (BIGINT) | **SCD Type 2** (Preserves historical fulfillment location) |
| **`dim_date`** | Role-playing Dimension | 1 row per calendar day | `full_date` | `date_key` (INT: `YYYYMMDD`) | Static Calendar (2016 - 2026) |
| **`dim_geography`** | Conformed Dimension | 1 row per (zip, city, state) | `(zip_code_prefix, city, state)` | `geography_key` (BIGINT) | Centroid aggregation |
| **`dim_payment_type`**| Conformed Dimension | 1 row per payment method | `payment_type` | `payment_type_key` (INT) | Static Conformed Category |
| **`fact_orders`** | Core Fact | **1 row per `order_id`** | `order_id` | `order_fact_key` (BIGINT) | Transaction Fact (Order financials & Delivery SLAs) |
| **`fact_order_items`**| Detailed Line Fact | **1 row per (`order_id`, `order_item_id`)** | `(order_id, order_item_id)`| `order_item_fact_key` (BIGINT) | Transaction Fact (Item price & freight) |
| **`fact_payments`** | Financial Split Fact | **1 row per (`order_id`, `payment_sequential`)**| `(order_id, payment_sequential)`| `payment_fact_key` (BIGINT) | Transaction Fact (Tenders & Installments) |
| **`fact_reviews`** | Customer Survey Fact | **1 row per (`review_id`, `order_id`)** | `(review_id, order_id)` | `review_fact_key` (BIGINT) | Transaction Fact (CSAT & Response latency) |

---

## 2. Preventing Multi-Granularity Double-Counting

### The Cartesian Fan-Out Problem
In e-commerce datasets, orders, items, payments, and reviews exist at different cardinalities:
- One order $\to$ Multiple items (1-to-N)
- One order $\to$ Multiple payment splits (1-to-N)
- One order $\to$ Multiple reviews (1-to-N)

Joining `fact_orders` to both `fact_order_items` and `fact_payments` creates a multi-table fan-out trap:
$$\text{Output Rows} = N_{\text{items}} \times N_{\text{payments}}$$
If an order contains 3 items and is paid with 2 payment installments, 6 rows are produced. A simple `SUM(price)` or `SUM(payment_value)` produces massive over-counting!

### How Our Transformation Layer Prevents Double-Counting:
1. **Pre-aggregation in CTEs**: `07_populate_fact_orders.sql` pre-aggregates item counts, total product values, and total freight in a Common Table Expression before joining to the order record.
2. **Order-Level Additive Metrics**: `fact_orders` stores consolidated `order_item_count`, `total_order_value`, and `total_freight_value`. Order-level sales reports query `fact_orders` directly and NEVER join line items or payments.
3. **Item-Level Independence**: `fact_order_items` captures unit metrics independently without joining payment tenders.

---

## 3. Financial Integrity & Margin Guidelines

> [!IMPORTANT]
> **Data Limitation Disclaimer**: The Olist dataset records consumer transaction prices and shipping freight fees. It **does not** provide merchant Cost of Goods Sold (COGS) or product acquisition expenses.
> - **Freight is not product profit**: Freight values reflect courier transit charges paid by customers.
> - **No False Margin Reporting**: Do not report net profit or gross margin percentages unless verified product acquisition cost data is provided. Gross Merchandise Value (GMV) is defined strictly as $\text{Total Product Revenue} + \text{Total Freight Charged}$.

---

## 4. Semantic Reporting Views (`analytics` schema)

The following 9 business reporting views are implemented in `database/views/08_reporting_views.sql`:

1. **`vw_daily_sales`**: Daily order counts, items sold, product revenue, freight revenue, and average order value.
2. **`vw_monthly_sales`**: Historical monthly sales volume, revenue velocity, and quarterly rollups.
3. **`vw_category_performance`**: Item-level product category revenue, units sold, and average price benchmarks.
4. **`vw_customer_summary`**: Customer lifetime value (LTV), repeat purchase frequency, and retention metrics.
5. **`vw_seller_performance`**: Merchant sales volume, fulfillment volume, and catalog pricing.
6. **`vw_delivery_performance`**: Logistics transit duration in days, SLA on-time percentages, and delivery speed by state.
7. **`vw_payment_summary`**: Payment instrument distribution, split tender share, and installment averages.
8. **`vw_review_summary`**: CSAT score distributions, review engagement with titles/messages, and response latency.
9. **`vw_geographic_performance`**: Regional customer and order distribution across Brazilian states and metropolitan areas.
