# Power BI Semantic Data Model Specification

## 1. Architecture Overview

The Power BI reporting model is structured as a **Kimball Star Schema** using the PostgreSQL `warehouse` schema. 

The semantic model separates transaction grains into distinct fact tables to strictly prevent **double-counting errors** during metric aggregation (e.g. joining order payments to line items creates a Cartesian explosion).

```mermaid
erDiagram
    dim_date ||--o{ fact_orders : "order_purchase_date_key (1:N)"
    dim_customer ||--o{ fact_orders : "customer_key (1:N)"
    dim_geography ||--o{ dim_customer : "geography_key (1:N)"
    dim_geography ||--o{ dim_seller : "geography_key (1:N)"
    
    fact_orders ||--o{ fact_order_items : "order_key (1:N)"
    dim_product ||--o{ fact_order_items : "product_key (1:N)"
    dim_seller ||--o{ fact_order_items : "seller_key (1:N)"
    
    fact_orders ||--o{ fact_payments : "order_key (1:N)"
    dim_payment_type ||--o{ fact_payments : "payment_type_key (1:N)"
    
    fact_orders ||--o{ fact_reviews : "order_key (1:N)"
```

---

## 2. Table Specifications & Cardinalities

### Fact Tables

| Fact Table | Grain | Primary Surrogate Key | Foreign Keys | Row Count | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`fact_orders`** | One row per customer order | `order_key` (PK) | `customer_key`, `order_purchase_date_key` | 99,441 | Primary transaction fact for Revenue, Order Counts, AOV, and Delivery SLA tracking. |
| **`fact_order_items`** | One row per line item SKU | `order_item_key` (PK) | `order_key`, `product_key`, `seller_key` | 112,650 | Product category sales, item prices, and seller fulfillment analytics. |
| **`fact_payments`** | One row per payment tender | `payment_key` (PK) | `order_key`, `payment_type_key` | 103,886 | Multi-tender transaction splits, installments, and payment values. |
| **`fact_reviews`** | One row per survey rating | `review_key` (PK) | `order_key`, `review_date_key` | 99,224 | Customer satisfaction ratings (1-5 stars) and feedback logs. |

---

### Dimension Tables

| Dimension Table | Grain | Surrogate Key | SCD Strategy | Business Attributes |
| :--- | :--- | :--- | :--- | :--- |
| **`dim_customer`** | One row per unique customer | `customer_key` (PK) | Type 1 (Overwrite) | `customer_id`, `customer_unique_id`, `city`, `state`, `geography_key` |
| **`dim_product`** | One row per product SKU | `product_key` (PK) | Type 1 (Overwrite) | `product_id`, `product_category_name_english`, `weight_g`, `length_cm`, `photos_qty` |
| **`dim_seller`** | One row per merchant | `seller_key` (PK) | Type 1 (Overwrite) | `seller_id`, `seller_city`, `seller_state`, `geography_key` |
| **`dim_date`** | One row per calendar day | `date_key` (PK) | Fixed Calendar | `date`, `year`, `quarter`, `month`, `month_name`, `day`, `day_of_week`, `is_weekend` |
| **`dim_geography`** | One row per postal prefix | `geography_key` (PK) | Type 1 (Overwrite) | `zip_code_prefix`, `city`, `state`, `macro_region`, `latitude`, `longitude` |
| **`dim_payment_type`**| One row per tender type | `payment_type_key` (PK) | Static | `payment_type_name` (`credit_card`, `boleto`, `voucher`, `debit_card`) |

---

## 3. Recommended Power BI Model Relationships

All relationships must be configured in **Model View** in Power BI Desktop:

| From Table (Dimension) | From Column | To Table (Fact) | To Column | Cardinality | Cross Filter Direction | Active |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `dim_date` | `date_key` | `fact_orders` | `order_purchase_date_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_customer` | `customer_key` | `fact_orders` | `customer_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_geography` | `geography_key` | `dim_customer` | `geography_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_geography` | `geography_key` | `dim_seller` | `geography_key` | 1 to Many (1:*) | Single | **Yes** |
| `fact_orders` | `order_key` | `fact_order_items` | `order_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_product` | `product_key` | `fact_order_items` | `product_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_seller` | `seller_key` | `fact_order_items` | `seller_key` | 1 to Many (1:*) | Single | **Yes** |
| `fact_orders` | `order_key` | `fact_payments` | `order_key` | 1 to Many (1:*) | Single | **Yes** |
| `dim_payment_type` | `payment_type_key` | `fact_payments` | `payment_type_key` | 1 to Many (1:*) | Single | **Yes** |
| `fact_orders` | `order_key` | `fact_reviews` | `order_key` | 1 to Many (1:*) | Single | **Yes** |

> [!IMPORTANT]
> **Anti-Double-Counting Rules in DAX**:
> 1. Never summarize `fact_orders[total_order_value]` when grouping by `dim_product` attributes directly without DAX measures that scope through `fact_order_items`.
> 2. For category-level revenue, use `SUM(fact_order_items[price])`. For overall company GMV, use `SUM(fact_orders[total_order_value])`.
> 3. Never set Cross-Filter Direction to **Both** between `fact_orders` and `fact_order_items` as this causes ambiguity and synthetic Cartesian inflation across payment and review aggregations.

---

## 4. Date Table Configuration

In Power BI Desktop:
1. Select `dim_date` in the Data pane.
2. In the **Table tools** ribbon, click **Mark as date table**.
3. Select column: `dim_date[date]`.
4. Validate that date format is `YYYY-MM-DD`.
5. Set Sort By Column:
   - Sort `month_name` by `month` (1-12) to ensure chronological chart ordering.
   - Sort `day_name` by `day_of_week` (1-7).
