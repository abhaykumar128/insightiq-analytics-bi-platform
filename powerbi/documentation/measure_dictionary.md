# Power BI Measure Dictionary

| Measure Name | Display Folder | Return Type | Format String | Source Table(s) | Table Grain | Formula Summary | Null Handling Policy | Limitations & Governance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Total Revenue`** | Sales | Currency | `R$ #,##0.00` | `fact_orders` | Valid Order | `SUM(total_order_value)` | Returns `BLANK()` if no orders match filter. | Excludes canceled and unavailable orders. |
| **`Total Orders`** | Sales | Whole Number | `#,##0` | `fact_orders` | Valid Order | `DISTINCTCOUNT(order_id)` | Returns `0` if filter context produces empty table. | Measures completed transactions. |
| **`Average Order Value`** | Sales | Currency | `R$ #,##0.00` | `fact_orders` | Valid Order | `[Total Revenue] / [Total Orders]` | `DIVIDE(..., BLANK())` returns `BLANK()` on zero orders. | Extreme ticket values in Watches skew mean upwards. |
| **`Item Level Revenue`**| Sales | Currency | `R$ #,##0.00` | `fact_order_items`| Order Item | `SUM(price)` | Returns `0.00` if no items found. | Used strictly when slicing by `dim_product`. |
| **`Total Freight Value`**| Sales | Currency | `R$ #,##0.00` | `fact_orders` | Valid Order | `SUM(total_freight_value)` | Returns `BLANK()` on empty orders. | Freight is postage cost to buyer, not carrier margin. |
| **`Previous Month Revenue`**| Time Intelligence| Currency | `R$ #,##0.00` | `fact_orders`, `dim_date` | Order & Day | `CALCULATE([Total Revenue], DATEADD(..., -1, MONTH))` | Returns `BLANK()` for first available month in date dimension. | Requires active date table link. |
| **`Month-over-Month Growth`**| Time Intelligence| Percentage | `+0.0%;-0.0%;0.0%`| `fact_orders`, `dim_date` | Order & Day | `([Total Revenue] - [Prev Month]) / [Prev Month]` | Returns `BLANK()` if current or prior month is empty. | Never displays synthetic growth from null base. |
| **`Previous Year Revenue`** | Time Intelligence| Currency | `R$ #,##0.00` | `fact_orders`, `dim_date` | Order & Day | `CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(...))` | Returns `BLANK()` for initial history year (2016). | Assumes full prior calendar year dates. |
| **`Year-over-Year Growth`** | Time Intelligence| Percentage | `+0.0%;-0.0%;0.0%`| `fact_orders`, `dim_date` | Order & Day | `([Total Revenue] - [Prev Year]) / [Prev Year]` | Returns `BLANK()` if baseline year has no orders. | Never assumes zero baseline as 100% growth. |
| **`Total Customers`** | Customers | Whole Number | `#,##0` | `dim_customer` | Unique Buyer | `DISTINCTCOUNT(customer_unique_id)` | Returns `0` if no customers match. | Evaluated on `customer_unique_id`, not order key. |
| **`Repeat Customers`** | Customers | Whole Number | `#,##0` | `dim_customer`, `fact_orders` | Unique Buyer | `COUNTROWS(FILTER(..., order_count >= 2))` | Returns `0` if no repeat buyers exist. | Reflects buyers with $\ge 2$ lifetime transactions. |
| **`Repeat Customer Rate`**| Customers | Percentage | `0.0%` | `dim_customer`, `fact_orders` | Unique Buyer | `[Repeat Customers] / [Total Customers]` | Returns `0.0%` if customer base is non-zero. | Industry baseline for marketplace sellers (~3-5%). |
| **`Orders per Customer`**| Customers | Decimal | `0.00` | `dim_customer`, `fact_orders` | Unique Buyer | `[Total Orders] / [Total Customers]` | Returns `BLANK()` if denominator is zero. | Customer lifetime transaction frequency. |
| **`Average Delivery Days`**| Logistics | Decimal | `0.0 "days"` | `fact_orders` | Delivered Order| `AVERAGE(delivery_duration_days)` | Returns `BLANK()` if no delivered orders. | Null delivery dates (in transit) excluded. |
| **`Late Orders`** | Logistics | Whole Number | `#,##0` | `fact_orders` | Delivered Order| `COUNTROWS(is_late = TRUE)` | Returns `0` if all on-time. | Evaluated only where delivery is completed. |
| **`Late Delivery Rate`**| Logistics | Percentage | `0.0%` | `fact_orders` | Delivered Order| `[Late Orders] / [Total Delivered Orders]` | Returns `0.0%` if zero late orders. | Measures SLA breaches against promised date. |
| **`On-Time Delivery Rate`**| Logistics | Percentage | `0.0%` | `fact_orders` | Delivered Order| `1.0 - [Late Delivery Rate]` | Returns `BLANK()` if late rate is blank. | Benchmark is $>90\%$ in e-commerce fulfillment. |
| **`Order Cancellation Rate`**| Logistics | Percentage | `0.00%` | `fact_orders` | Order | `[Canceled Orders] / [Total Orders]` | Returns `0.00%` if zero cancellations. | Tracks pre-fulfillment merchant drops. |
| **`Average Review Score`**| Reviews | Decimal | `0.00` | `fact_reviews` | Survey Rating | `AVERAGE(review_score)` | Returns `BLANK()` if zero reviews submitted. | Range is $1.00$ to $5.00$ stars. |
| **`Total Reviews`** | Reviews | Whole Number | `#,##0` | `fact_reviews` | Survey Rating | `COUNTROWS(fact_reviews)` | Returns `0` on empty selection. | ~90% of buyers submit feedback surveys. |
| **`Positive Review Rate`**| Reviews | Percentage | `0.0%` | `fact_reviews` | Survey Rating | `[Reviews >= 4 Stars] / [Total Reviews]` | Returns `0.0%` if no positive reviews. | Proportion of satisfied ratings (4 or 5 stars). |

> [!CAUTION]
> **Data Governance Notice**:
> The Olist Brazilian E-Commerce dataset does not contain merchant product acquisition costs or COGS. Therefore, **Profit**, **Gross Margin**, and **Net Income** metrics are strictly excluded from this model to maintain enterprise reporting integrity.
