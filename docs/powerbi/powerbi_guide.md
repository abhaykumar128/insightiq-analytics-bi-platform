# Power BI Reporting Implementation Master Guide

**Project**: Analytics Intelligence & BI Reporting Platform (`analytics-bi-platform`)  
**Data Source**: PostgreSQL 16 Analytics Warehouse (`analytics_warehouse`)  
**Model Architecture**: Kimball Star Schema (6 Dimensions, 4 Facts)  
**Report Suite Path**: `docs/powerbi/` and `powerbi/`  

---

## 1. Overview & Document Index

This guide serves as the master navigation index for building, connecting, and maintaining the enterprise Power BI reporting model powered by the PostgreSQL data warehouse.

### Detailed Power BI Documentation Modules:
1. [Connection Guide](file:///docs/powerbi/connection_guide.md): Step-by-step instructions for connecting Power BI Desktop to PostgreSQL via Npgsql/ODBC, DirectQuery vs. Import mode, and On-Premises Data Gateway setup.
2. [Data Model Specification](file:///docs/powerbi/data_model.md): Kimball Star Schema relationship diagram, cardinality settings (`1:*`), single cross-filter direction enforcement, and anti-double-counting architecture.
3. [DAX Measures Library](file:///docs/powerbi/dax_measures.md): Production-grade DAX formulas across Sales, Time Intelligence, Customer Cohorts, Logistics/SLAs, and CSAT Reviews.
4. [Measure Dictionary](file:///docs/powerbi/measure_dictionary.md): Tabular lookup dictionary detailing measure names, data types, format strings, and null handling.
5. [Dashboard Visual Specification](file:///docs/powerbi/dashboard_specification.md): Complete page layout grids, card configurations, charts, and dark theme color tokens (`#0A1530`, `#1E293B`, `#3B82F6`).

---

## 2. Kimball Star Schema Architecture

```
                  ┌──────────────┐
                  │   dim_date   │
                  └──────┬───────┘
                         │ 1
                         │ *
┌──────────────┐  *   ┌──┴─────────────┐   *   ┌──────────────┐
│ dim_customer ├───┬──┤  fact_orders   ├───┬───┤ dim_seller   │
└──────────────┘   │  └────────────────┘   │   └──────────────┘
                   │                       │
                   │ *                   * │
              ┌────┴───────────────────────┴────┐
              │        fact_order_items         │
              └──────────────┬──────────────────┘
                             │ *
                             │ 1
                      ┌──────┴───────┐
                      │ dim_product  │
                      └──────────────┘
```

### Critical Modeling Rules:
- **Header vs. Item Facts**: Never sum `fact_orders` amounts when joined directly to `fact_order_items`. Header metrics (order counts, delivery durations) query `fact_orders`. Monetary merchandise amounts query `fact_order_items`.
- **Single Cross-Filter Direction**: All relationships are configured as **Single (`dim -> fact`)** to prevent ambiguous circular filter paths.
- **Mark as Date Table**: `dim_date` is marked as the official date table using the `full_date` column for DAX time-intelligence functions (`TOTALYTD`, `SAMEPERIODLASTYEAR`).

---

## 3. Core DAX Measure Formulas

### Total Net Merchandise Revenue
```dax
Total Net Revenue = 
SUMX(
    fact_order_items,
    fact_order_items[price]
)
```

### Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE(
    [Total Net Revenue],
    [Total Orders],
    0
)
```

### On-Time Delivery Rate (%)
```dax
On-Time Delivery Rate = 
VAR TotalDelivered = 
    CALCULATE(
        COUNTROWS(fact_orders),
        fact_orders[order_status] = "delivered"
    )
VAR OnTimeOrders = 
    CALCULATE(
        COUNTROWS(fact_orders),
        fact_orders[order_status] = "delivered",
        fact_orders[is_late_delivery] = FALSE()
    )
RETURN
    DIVIDE(OnTimeOrders, TotalDelivered, 0)
```

---

## 4. 4-Page Dashboard Structure

| Page | Target Audience | Primary Visuals |
|---|---|---|
| **Page 1: Executive Overview** | C-Suite / VPs | 6 Top-line KPI Cards, Monthly GMV Trend, Geographic Map, Top Categories |
| **Page 2: Sales Analytics** | Commercial Directors | Daily/Monthly Sales, AOV by Month, Payment Method Split, YoY Growth |
| **Page 3: Customer Intelligence** | Marketing & Retention | Unique Buyers, Repeat Rate (3.1%), RFM Segment Matrix, State Distribution |
| **Page 4: Logistics & Operations** | Supply Chain Managers | Average Delivery Days (12.5d), Carrier SLA Rate (92.1%), Freight Disparities |
