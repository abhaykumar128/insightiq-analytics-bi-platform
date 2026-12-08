# Power BI Connection Guide: PostgreSQL Analytics Warehouse

This guide documents the exact procedure for connecting **Power BI Desktop** and **Power BI Service** to the `analytics_warehouse` PostgreSQL database.

---

## 1. Prerequisites

1. **Power BI Desktop** (Latest 64-bit version recommended).
2. **Npgsql PostgreSQL .NET Data Provider** or the **PostgreSQL ODBC Driver (psqlODBC)**.
   - Power BI Desktop includes built-in support for PostgreSQL via Npgsql.
   - If prompted for Npgsql installation, download and install the Npgsql MSI package from [Npgsql GitHub Releases](https://github.com/npgsql/npgsql/releases).
3. **Database Server Access**:
   - Host: `localhost` (or server IP / cloud DNS)
   - Port: `5432`
   - Database: `analytics_warehouse`
   - User: `postgres` (or dedicated reporting service account `pbi_readonly`)
   - Default Schemas to Load: `warehouse`, `analytics`

---

## 2. Connection Procedure in Power BI Desktop

### Step 1: Open Data Source Dialog
1. Launch **Power BI Desktop**.
2. On the **Home** tab of the ribbon, click **Get Data** -> **More...**.
3. Select **Database** -> **PostgreSQL database** -> Click **Connect**.

### Step 2: Configure Connection Parameters
- **Server**: `localhost:5432` (or your host IP)
- **Database**: `analytics_warehouse`
- **Data Connectivity mode**:
  - **Import (Recommended for Development & Performance)**: Ingests memory-compressed VertiPaq copies into the `.pbix` file. Yields high DAX evaluation performance and full time-intelligence capabilities.
  - **DirectQuery (Alternative for Real-Time Warehouses)**: Pushes DAX queries as SQL `SELECT` statements directly down to PostgreSQL. Recommended if warehouse updates frequently and real-time reflection is required.

*Advanced options (Optional SQL Statement)*: Leave blank to use table navigation and query folding, or specify schema-scoped views if connecting only to `analytics` materialized views.

### Step 3: Enter Database Credentials
1. Select the **Database** authentication tab (not Windows or Microsoft account).
2. Enter User name: `postgres` (or `bi_reporting_user`).
3. Enter Password.
4. Select the level to apply settings: `localhost:5432` -> Click **Connect**.
5. If an encryption prompt appears stating *"The server doesn't support an encrypted connection"*, click **OK** to proceed if connecting locally without SSL. For production, enable SSL in PostgreSQL `postgresql.conf`.

### Step 4: Navigator — Select Warehouse Tables
In the **Navigator** window, expand `analytics_warehouse` and select the following tables:

#### Kimball Warehouse Facts:
- `warehouse.fact_orders`
- `warehouse.fact_order_items`
- `warehouse.fact_payments`
- `warehouse.fact_reviews`

#### Kimball Warehouse Dimensions:
- `warehouse.dim_customer`
- `warehouse.dim_product`
- `warehouse.dim_seller`
- `warehouse.dim_date`
- `warehouse.dim_geography`
- `warehouse.dim_payment_type`

#### Optional Pre-aggregated Analytics Views:
- `analytics.vw_daily_sales`
- `analytics.vw_monthly_sales`
- `analytics.vw_category_performance`
- `analytics.vw_delivery_performance`

Click **Transform Data** (Power Query) to review data types prior to loading into the semantic model.

---

## 3. Power Query Transformations & Best Practices

1. **Remove Audit Columns**:
   - In Power Query, remove ETL tracking columns (`etl_batch_id`, `created_at`, `updated_at`, `row_hash`) from user-facing reports to minimize memory overhead.
2. **Ensure Key Types**:
   - Surrogate keys (`order_key`, `customer_key`, `product_key`, etc.) should be formatted as **Whole Number** (`Int64.Type`).
   - Business UUIDs (`order_id`, `customer_unique_id`) should be formatted as **Text**.
3. **Date Formats**:
   - Ensure `order_purchase_date_key` joins against `dim_date[date_key]`.
4. **Click Close & Apply** to load tables into the Power BI semantic model.

---

## 4. Power BI Service & Scheduled Refresh Setup

To configure automated scheduled refreshes in **Power BI Service (app.powerbi.com)**:

1. Install the **Power BI On-Premises Data Gateway** on the host machine where PostgreSQL resides.
2. In Power BI Service:
   - Navigate to **Settings** -> **Manage Gateways**.
   - Add a new Data Source:
     - Data Source Type: **PostgreSQL**
     - Server: `localhost:5432` (or host machine name)
     - Database: `analytics_warehouse`
     - Authentication: Basic (Username + Password)
3. In your published semantic model:
   - Expand **Gateway Connection** and map to the active gateway.
   - Expand **Scheduled Refresh**:
     - Keep your data up to date: **On**
     - Frequency: **Daily / Hourly**
     - Time Zone: Selected local time zone
     - Notification on refresh failure: Enabled
