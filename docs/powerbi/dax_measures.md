# Power BI DAX Measure Library

This library defines the standardized **Data Analysis Expressions (DAX)** calculations for the `analytics_warehouse` semantic model.

Create a dedicated empty calculated table in Power BI Desktop named `_Measures` to house all business calculations organized in display folders.

---

## 1. Sales & Revenue Measures (`📁 Sales`)

### [Total Revenue]
Gross Merchandise Value across completed, non-canceled marketplace customer orders.
```dax
Total Revenue = 
CALCULATE(
    SUM(fact_orders[total_order_value]),
    fact_orders[order_status] <> "canceled",
    fact_orders[order_status] <> "unavailable"
)
```
*Format String:* `R$ #,##0.00`

---

### [Total Orders]
Total unique completed orders.
```dax
Total Orders = 
CALCULATE(
    DISTINCTCOUNT(fact_orders[order_id]),
    fact_orders[order_status] <> "canceled",
    fact_orders[order_status] <> "unavailable"
)
```
*Format String:* `#,##0`

---

### [Average Order Value]
Average basket expenditure per completed order.
```dax
Average Order Value = 
DIVIDE(
    [Total Revenue],
    [Total Orders],
    BLANK()
)
```
*Format String:* `R$ #,##0.00`

---

### [Item Level Revenue]
Direct product revenue (excluding freight) from line items. Used for product and category reporting.
```dax
Item Level Revenue = 
SUM(fact_order_items[price])
```
*Format String:* `R$ #,##0.00`

---

### [Total Freight Value]
Total customer postage and freight expenditure.
```dax
Total Freight Value = 
CALCULATE(
    SUM(fact_orders[total_freight_value]),
    fact_orders[order_status] <> "canceled",
    fact_orders[order_status] <> "unavailable"
)
```
*Format String:* `R$ #,##0.00`

---

## 2. Time Intelligence Measures (`📁 Time Intelligence`)

### [Previous Month Revenue]
Total revenue evaluated over the prior calendar month.
```dax
Previous Month Revenue = 
CALCULATE(
    [Total Revenue],
    DATEADD(dim_date[date], -1, MONTH)
)
```
*Format String:* `R$ #,##0.00`

---

### [Month-over-Month Revenue Growth %]
Relative percentage delta in revenue comparing the current month to the immediately preceding month.
```dax
Month-over-Month Growth = 
VAR CurrentRev = [Total Revenue]
VAR PrevRev = [Previous Month Revenue]
RETURN
    IF(
        ISBLANK(CurrentRev) || ISBLANK(PrevRev) || PrevRev = 0,
        BLANK(),
        DIVIDE(CurrentRev - PrevRev, PrevRev, BLANK())
    )
```
*Format String:* `+0.0%;-0.0%;0.0%`

---

### [Previous Year Revenue]
Total revenue evaluated over the same period in the prior year.
```dax
Previous Year Revenue = 
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR(dim_date[date])
)
```
*Format String:* `R$ #,##0.00`

---

### [Year-over-Year Revenue Growth %]
Year-over-year revenue change.
```dax
Year-over-Year Growth = 
VAR CurrentRev = [Total Revenue]
VAR PriorYearRev = [Previous Year Revenue]
RETURN
    IF(
        ISBLANK(CurrentRev) || ISBLANK(PriorYearRev) || PriorYearRev = 0,
        BLANK(),
        DIVIDE(CurrentRev - PriorYearRev, PriorYearRev, BLANK())
    )
```
*Format String:* `+0.0%;-0.0%;0.0%`

---

## 3. Customer Intelligence Measures (`📁 Customers`)

### [Total Customers]
Unique buyer count evaluated on `customer_unique_id`.
```dax
Total Customers = 
DISTINCTCOUNT(dim_customer[customer_unique_id])
```
*Format String:* `#,##0`

---

### [Repeat Customers]
Count of unique customers with 2 or more lifetime transactions.
```dax
Repeat Customers = 
COUNTROWS(
    FILTER(
        VALUES(dim_customer[customer_unique_id]),
        CALCULATE(DISTINCTCOUNT(fact_orders[order_id])) >= 2
    )
)
```
*Format String:* `#,##0`

---

### [Repeat Customer Rate]
Proportion of unique buyers who have placed 2 or more orders.
```dax
Repeat Customer Rate = 
DIVIDE(
    [Repeat Customers],
    [Total Customers],
    0.0
)
```
*Format String:* `0.0%`

---

### [Orders per Customer]
Average lifetime order frequency.
```dax
Orders per Customer = 
DIVIDE(
    [Total Orders],
    [Total Customers],
    BLANK()
)
```
*Format String:* `0.00`

---

## 4. Operational & Delivery Measures (`📁 Logistics`)

### [Average Delivery Days]
Mean door-to-door transit time from customer purchase to carrier delivery.
```dax
Average Delivery Days = 
CALCULATE(
    AVERAGE(fact_orders[delivery_duration_days]),
    fact_orders[order_status] = "delivered",
    NOT(ISBLANK(fact_orders[delivery_duration_days]))
)
```
*Format String:* `0.0 "days"`

---

### [Late Orders]
Count of delivered orders where actual delivery surpassed estimated delivery date.
```dax
Late Orders = 
CALCULATE(
    COUNTROWS(fact_orders),
    fact_orders[order_status] = "delivered",
    fact_orders[is_late] = TRUE()
)
```
*Format String:* `#,##0`

---

### [Late Delivery Rate]
Proportion of delivered shipments that missed SLA commitment.
```dax
Late Delivery Rate = 
DIVIDE(
    [Late Orders],
    CALCULATE(COUNTROWS(fact_orders), fact_orders[order_status] = "delivered"),
    0.0
)
```
*Format String:* `0.0%`

---

### [On-Time Delivery Rate]
Complementary SLA success metric.
```dax
On-Time Delivery Rate = 
IF(
    ISBLANK([Late Delivery Rate]),
    BLANK(),
    1.0 - [Late Delivery Rate]
)
```
*Format String:* `0.0%`

---

### [Order Cancellation Rate]
Percentage of total orders that were canceled before completion.
```dax
Order Cancellation Rate = 
VAR TotalAllOrders = COUNTROWS(fact_orders)
VAR CanceledOrders = CALCULATE(COUNTROWS(fact_orders), fact_orders[order_status] = "canceled")
RETURN
    DIVIDE(CanceledOrders, TotalAllOrders, 0.0)
```
*Format String:* `0.00%`

---

## 5. Customer Review Measures (`📁 Reviews`)

### [Average Review Score]
Mean customer satisfaction score (1 to 5 stars).
```dax
Average Review Score = 
AVERAGE(fact_reviews[review_score])
```
*Format String:* `0.00`

---

### [Total Reviews]
Total survey responses collected.
```dax
Total Reviews = 
COUNTROWS(fact_reviews)
```
*Format String:* `#,##0`

---

### [Positive Review Rate %]
Percentage of reviews rated 4 or 5 stars.
```dax
Positive Review Rate = 
VAR PositiveReviews = CALCULATE(COUNTROWS(fact_reviews), fact_reviews[review_score] >= 4)
RETURN
    DIVIDE(PositiveReviews, [Total Reviews], 0.0)
```
*Format String:* `0.0%`
