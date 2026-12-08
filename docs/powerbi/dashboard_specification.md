# Power BI Dashboard Visual Specifications

## 1. Global Report Canvas & Theme Guidelines

- **Canvas Size**: 16:9 Widescreen ($1920 \times 1080$ pixels).
- **Theme Palette (Enterprise Analytics Dark)**:
  - Background Canvas: `#0A1530` (Deep Navy)
  - Card & Visual Containers: `#1E2128` (Charcoal) with `#334155` subtle border
  - Primary Accent: `#3B82F6` (Electric Blue)
  - Secondary Accent: `#8B5CF6` (Violet)
  - Success Indicator: `#10B981` (Emerald)
  - Warning Indicator: `#F59E0B` (Amber)
  - Danger / Late Alert: `#F43F5E` (Rose)
  - Primary Text: `#F8FAFC` (Slate 50)
  - Secondary Text: `#94A3B8` (Slate 400)
- **Typography**: Segoe UI / Inter (Headers: 14pt Semi-bold, Values: 22-26pt Bold, Labels: 9-10pt Regular).
- **Global Slicers Banner (Top Header)**:
  - Date Range Slicer (Between: `dim_date[date]`)
  - State Slicer (Dropdown / Horizontal List: `dim_geography[state]`)
  - Product Category Slicer (Dropdown: `dim_product[product_category_name_english]`)

---

## 2. Page 1: Executive Overview

**Target Audience**: C-Suite, VP of Commerce, Head of Analytics.  
**Purpose**: High-level cross-functional telemetry on sales, orders, customer satisfaction, and fulfillment health.

### Layout Grid & Visuals

```
+---------------------------------------------------------------------------------------------------+
|  [Logo] Analytics Intelligence Platform - Executive Overview          [Date Slicer] [State Slicer] |
+---------------------------------------------------------------------------------------------------+
|  [Card 1]          [Card 2]         [Card 3]         [Card 4]         [Card 5]         [Card 6]    |
|  Total Revenue     Total Orders     Avg Order Value  Total Customers  Avg Review Score Late Deliv  |
|  R$ 15.42M         99.4K            R$ 154.10        96.1K            4.09 / 5.0       7.9%        |
+---------------------------------------------------------------------------------------------------+
|  [Visual 1: Line & Clustered Column Chart - 65% Width]            | [Visual 2: Donut Chart - 35%]  |
|  Monthly Revenue Trend (Line) vs Order Volume (Columns)           | Payment Tender Breakdown       |
|  X: dim_date[year_month] | Y1: [Total Revenue] | Y2: [Orders]     | Legend: dim_payment_type       |
|                                                                   | Values: [Total Revenue]        |
+---------------------------------------------------------------------------------------------------+
|  [Visual 3: Horizontal Bar Chart - 55% Width]                     | [Visual 4: Gauge Visuals - 45%]|
|  Top 10 Product Categories by Revenue                             | Logistics & SLA Health         |
|  Y: dim_product[category_english] | X: [Item Level Revenue]       | Gauge 1: [On-Time Rate] (92%)  |
|                                                                   | Gauge 2: [Avg Delivery Days]   |
+---------------------------------------------------------------------------------------------------+
```

1. **Card 1 to 6 (KPI Visuals)**:
   - Visual: **Card (New)** with callout values and reference trend arrows.
   - Measures: `[Total Revenue]`, `[Total Orders]`, `[Average Order Value]`, `[Total Customers]`, `[Average Review Score]`, `[Late Delivery Rate]`.
2. **Monthly Revenue & Order Trajectory**:
   - Visual: **Line and Clustered Column Chart**.
   - Shared Axis: `dim_date[year_month]` (chronologically sorted).
   - Column Y: `[Total Orders]` (Bar fill: `#8B5CF6`).
   - Line Y: `[Total Revenue]` (Stroke: `#3B82F6` with data markers).
3. **Payment Tender Breakdown**:
   - Visual: **Donut Chart**.
   - Legend: `dim_payment_type[payment_type_name]`.
   - Values: `[Total Revenue]`.
4. **Top 10 Product Categories**:
   - Visual: **Clustered Bar Chart** (Horizontal).
   - Y-Axis: `dim_product[product_category_name_english]` (Top 10 filter applied).
   - X-Axis: `[Item Level Revenue]`.
5. **Logistics Health Gauges**:
   - Visual: **Gauge Visual** targeting `[On-Time Delivery Rate]` with $90\%$ target callout.

---

## 3. Page 2: Sales Analytics

**Target Audience**: Commercial Director, Category Managers, Revenue Operations.  
**Purpose**: Granular analysis of revenue growth rates, time-based comparisons, geographic yield, and category margins.

### Layout & Visuals

1. **Top Metric Banner**:
   - `[Total Revenue]`, `[Previous Month Revenue]`, `[Month-over-Month Growth]`, `[Year-over-Year Growth]`, `[Average Order Value]`.
2. **Time-Series Revenue Matrix**:
   - Visual: **Matrix Visual**.
   - Rows: `dim_date[year]`, `dim_date[month_name]`.
   - Values: `[Total Revenue]`, `[Total Orders]`, `[Average Order Value]`, `[MoM Growth]`, `[YoY Growth]`.
   - Conditional Formatting: Background heat-map on `[MoM Growth]` ($>0\%$ green, $<0\%$ rose).
3. **Daily & Monthly Revenue Trajectory**:
   - Visual: **Area Chart** with date drill-down hierarchy (`Year` -> `Quarter` -> `Month` -> `Day`).
   - Values: `[Total Revenue]`.
4. **Geographic Revenue Distribution (State-wise)**:
   - Visual: **Shape Map / Filled Map** (Brazil federative units).
   - Location: `dim_geography[state]`.
   - Color Saturation: `[Total Revenue]`.
5. **Decomposition Tree**:
   - Visual: **Decomposition Tree**.
   - Analyze: `[Total Revenue]`.
   - Explain by: `dim_geography[macro_region]`, `dim_product[product_category_name_english]`, `dim_payment_type[payment_type_name]`.

---

## 4. Page 3: Customer Analytics

**Target Audience**: Marketing Team, Retention Specialist, CRM Lead.  
**Purpose**: Buyer retention patterns, new vs. repeat customer rates, RFM behavioral cohorts, and buyer geography.

### Layout & Visuals

1. **Customer KPI Cards**:
   - `[Total Customers]` ($96,096$), `[Repeat Customers]` ($3,000+$), `[Repeat Customer Rate]` ($3.1\%$), `[Orders per Customer]` ($1.03$).
2. **RFM Segmentation Matrix**:
   - Visual: **Scatter Plot & Matrix**.
   - X-Axis: Recency (Days since last order).
   - Y-Axis: Monetary Value (Total historical spend).
   - Bubble Size: Frequency (Order count).
   - Legend / Groups: RFM Segment (`Champions`, `Loyal`, `Potential`, `At Risk`, `Hibernating`).
3. **New vs. Returning Customer Ratio**:
   - Visual: **100% Stacked Bar Chart** across monthly cohorts.
4. **Customer Geographic Density**:
   - Visual: **Clustered Bar Chart**.
   - Y-Axis: `dim_geography[state]`.
   - X-Axis: `[Total Customers]`.
   - Tooltip: State share of total customer base.

---

## 5. Page 4: Operational Analytics

**Target Audience**: Logistics Manager, Supply Chain Director, Carrier Partners.  
**Purpose**: Track carrier turnaround speeds, on-time delivery SLA compliance, freight cost ratios, and customer review scores.

### Layout & Visuals

1. **Logistics Health Cards**:
   - `[Average Delivery Days]` ($12.5$ days), `[On-Time Delivery Rate]` ($92.1\%$), `[Late Delivery Rate]` ($7.9\%$), `[Order Cancellation Rate]` ($0.63\%$).
2. **Carrier Transit Latency by State**:
   - Visual: **Clustered Bar Chart**.
   - Y-Axis: `dim_geography[state]`.
   - X-Axis: `[Average Delivery Days]`.
   - Reference Line: Target SLA ($12.0$ days threshold line in `#F59E0B`).
3. **Freight Cost vs. Basket Value Ratio**:
   - Visual: **Scatter Plot**.
   - X-Axis: `[Item Level Revenue]`.
   - Y-Axis: `[Total Freight Value]`.
   - Category / Details: `dim_product[product_category_name_english]`.
4. **Review Score Breakdown vs. Delivery Performance**:
   - Visual: **Clustered Column Chart**.
   - X-Axis: Rating Stars ($1$ to $5$ stars).
   - Column 1: Review Count.
   - Column 2: Average Delivery Duration for that rating cohort (highlighting how $>18$ day deliveries correlate directly with 1-star reviews).
5. **Order Status Funnel**:
   - Visual: **Funnel Visual**.
   - Category: `fact_orders[order_status]` (`Delivered` -> `Shipped` -> `Processing` -> `Canceled`).
   - Values: Order Counts.
