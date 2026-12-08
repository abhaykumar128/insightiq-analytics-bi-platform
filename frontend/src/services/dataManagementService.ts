import { api } from './api';

export interface ManagedDataset {
  id: string;
  name: string;
  filename: string;
  fileType: 'CSV' | 'PARQUET' | 'JSONL';
  fileSize: string;
  uploadDate: string;
  rowCount: number;
  columnCount: number;
  status: 'Ready' | 'Profiled' | 'Ingested' | 'Staged' | 'Processing';
  targetTable: string;
  description: string;
}

export interface ColumnSchema {
  name: string;
  inferredType: 'VARCHAR' | 'INTEGER' | 'NUMERIC' | 'TIMESTAMP' | 'UUID' | 'BOOLEAN';
  nullable: boolean;
  nullCount: number;
  nullPercentage: number;
  distinctCount: number;
  sampleValues: string[];
}

export interface PipelineStageInfo {
  id: string;
  name: string;
  order: number;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'skipped';
  description: string;
  duration?: string;
  recordsIn?: number;
  recordsOut?: number;
  errors?: string[];
}

export interface PipelineExecution {
  executionId: string;
  startTime: string;
  endTime?: string;
  duration: string;
  processedRecords: number;
  failedRecords: number;
  status: 'Idle' | 'Running' | 'Completed' | 'Failed';
  stages: PipelineStageInfo[];
}

export interface QualityCategoryScore {
  category: 'Completeness' | 'Uniqueness' | 'Validity' | 'Consistency' | 'Referential Integrity';
  weight: number;
  score: number;
  status: 'Pass' | 'Warning' | 'Fail';
  description: string;
  rulesTested: number;
  passedCount: number;
  failedCount: number;
}

export interface QualityIssue {
  id: string;
  ruleName: string;
  table: string;
  column: string;
  severity: 'CRITICAL' | 'WARNING' | 'INFO';
  description: string;
  affectedCount: number;
  sampleAnomaly: string;
}

export interface RejectedRecord {
  id: string;
  dataset: string;
  rowNumber: number;
  reason: string;
  rawPayload: Record<string, unknown>;
  quarantinedAt: string;
}

export interface WarehouseTable {
  name: string;
  type: 'FACT' | 'DIMENSION';
  schema: 'warehouse' | 'analytics';
  grain: string;
  rowCount: number;
  columnsCount: number;
  scdType?: 'Type 1 (Overwrite)' | 'Type 2 (Historical)';
  primaryKey: string;
  foreignKeys: string[];
  description: string;
}

export interface WarehouseView {
  name: string;
  description: string;
  grain: string;
  baseTables: string[];
  definitionSnippet: string;
}

const DEFAULT_DATASETS: ManagedDataset[] = [
  { id: 'ds-1', name: 'Customers Dataset', filename: 'olist_customers_dataset.csv', fileType: 'CSV', fileSize: '8.6 MB', uploadDate: '2026-11-20 14:22', rowCount: 99441, columnCount: 5, status: 'Staged', targetTable: 'stg_customers', description: 'Customer unique identifiers, zip code prefixes, cities, and Brazilian states' },
  { id: 'ds-2', name: 'Orders Dataset', filename: 'olist_orders_dataset.csv', fileType: 'CSV', fileSize: '16.8 MB', uploadDate: '2026-11-20 14:22', rowCount: 99441, columnCount: 8, status: 'Staged', targetTable: 'stg_orders', description: 'Order life-cycle events, timestamps, delivery estimates, and fulfillment statuses' },
  { id: 'ds-3', name: 'Order Items Dataset', filename: 'olist_order_items_dataset.csv', fileType: 'CSV', fileSize: '14.7 MB', uploadDate: '2026-11-20 14:23', rowCount: 112650, columnCount: 7, status: 'Staged', targetTable: 'stg_order_items', description: 'Line-item records linking orders to products and sellers with individual prices & freight' },
  { id: 'ds-4', name: 'Products Dataset', filename: 'olist_products_dataset.csv', fileType: 'CSV', fileSize: '2.3 MB', uploadDate: '2026-11-20 14:23', rowCount: 32951, columnCount: 9, status: 'Staged', targetTable: 'stg_products', description: 'Product dimensions, weight, photos quantity, and category taxonomy' },
  { id: 'ds-5', name: 'Sellers Dataset', filename: 'olist_sellers_dataset.csv', fileType: 'CSV', fileSize: '170 KB', uploadDate: '2026-11-20 14:24', rowCount: 3095, columnCount: 4, status: 'Staged', targetTable: 'stg_sellers', description: 'Merchant directory with zip code locations and geographic states' },
  { id: 'ds-6', name: 'Payments Dataset', filename: 'olist_order_payments_dataset.csv', fileType: 'CSV', fileSize: '5.5 MB', uploadDate: '2026-11-20 14:24', rowCount: 103886, columnCount: 5, status: 'Staged', targetTable: 'stg_payments', description: 'Multi-tender payment methods, installment choices, and monetary values' },
  { id: 'ds-7', name: 'Reviews Dataset', filename: 'olist_order_reviews_dataset.csv', fileType: 'CSV', fileSize: '13.8 MB', uploadDate: '2026-11-20 14:25', rowCount: 99224, columnCount: 7, status: 'Staged', targetTable: 'stg_reviews', description: 'Customer feedback scores (1-5), review comments, and feedback timestamps' },
  { id: 'ds-8', name: 'Geolocation Dataset', filename: 'olist_geolocation_dataset.csv', fileType: 'CSV', fileSize: '58.3 MB', uploadDate: '2026-11-20 14:25', rowCount: 1000163, columnCount: 5, status: 'Staged', targetTable: 'stg_geolocation', description: 'Latitude and longitude coordinates mapped to Brazilian postal codes' },
  { id: 'ds-9', name: 'Category Translation', filename: 'product_category_name_translation.csv', fileType: 'CSV', fileSize: '2.5 KB', uploadDate: '2026-11-20 14:26', rowCount: 71, columnCount: 2, status: 'Staged', targetTable: 'stg_category_translation', description: 'Portuguese to English product category taxonomy dictionary' },
];

const DEFAULT_SAMPLE_SCHEMA: Record<string, ColumnSchema[]> = {
  'olist_orders_dataset.csv': [
    { name: 'order_id', inferredType: 'VARCHAR', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 99441, sampleValues: ['e481f51cbdc54678b7cc49136f2d6af7', '53cdb24d67b043e37f444a4949f7149a'] },
    { name: 'customer_id', inferredType: 'VARCHAR', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 99441, sampleValues: ['9ef432eb625129730824e5051677353d', 'b0830fb4747a6c6d20dea0b8c802d7ef'] },
    { name: 'order_status', inferredType: 'VARCHAR', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 8, sampleValues: ['delivered', 'shipped', 'canceled'] },
    { name: 'order_purchase_timestamp', inferredType: 'TIMESTAMP', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 98875, sampleValues: ['2017-10-02 10:56:33', '2018-07-24 20:41:37'] },
    { name: 'order_approved_at', inferredType: 'TIMESTAMP', nullable: true, nullCount: 160, nullPercentage: 0.16, distinctCount: 90589, sampleValues: ['2017-10-02 11:07:15', '2018-07-26 03:24:27'] },
    { name: 'order_delivered_carrier_date', inferredType: 'TIMESTAMP', nullable: true, nullCount: 1783, nullPercentage: 1.79, distinctCount: 81018, sampleValues: ['2017-10-04 19:55:00', '2018-07-26 14:31:00'] },
    { name: 'order_delivered_customer_date', inferredType: 'TIMESTAMP', nullable: true, nullCount: 2965, nullPercentage: 2.98, distinctCount: 95664, sampleValues: ['2017-10-10 21:25:13', '2018-08-07 15:27:45'] },
    { name: 'order_estimated_delivery_date', inferredType: 'TIMESTAMP', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 459, sampleValues: ['2017-10-18 00:00:00', '2018-08-13 00:00:00'] },
  ],
};

const DEFAULT_SAMPLE_ROWS: Record<string, Record<string, unknown>[]> = {
  'olist_orders_dataset.csv': [
    { order_id: 'e481f51cbdc54678b7cc49136f2d6af7', customer_id: '9ef432eb625129730824e5051677353d', order_status: 'delivered', order_purchase_timestamp: '2017-10-02 10:56:33', order_approved_at: '2017-10-02 11:07:15', order_delivered_carrier_date: '2017-10-04 19:55:00', order_delivered_customer_date: '2017-10-10 21:25:13', order_estimated_delivery_date: '2017-10-18 00:00:00' },
    { order_id: '53cdb24d67b043e37f444a4949f7149a', customer_id: 'b0830fb4747a6c6d20dea0b8c802d7ef', order_status: 'delivered', order_purchase_timestamp: '2018-07-24 20:41:37', order_approved_at: '2018-07-26 03:24:27', order_delivered_carrier_date: '2018-07-26 14:31:00', order_delivered_customer_date: '2018-08-07 15:27:45', order_estimated_delivery_date: '2018-08-13 00:00:00' },
    { order_id: '47770eb9100c2d0c44946d9cf07ec65d', customer_id: '41ce2a54c0b03bf3443c3d931a367089', order_status: 'delivered', order_purchase_timestamp: '2018-08-08 08:38:49', order_approved_at: '2018-08-08 08:55:23', order_delivered_carrier_date: '2018-08-08 13:50:00', order_delivered_customer_date: '2018-08-17 18:06:29', order_estimated_delivery_date: '2018-09-04 00:00:00' },
    { order_id: '949d5b44dbf5deee189a0f144ce71acc', customer_id: 'f88197465ea7920adcddec73724779fc', order_status: 'delivered', order_purchase_timestamp: '2017-11-18 19:28:06', order_approved_at: '2017-11-18 19:45:59', order_delivered_carrier_date: '2017-11-22 13:39:59', order_delivered_customer_date: '2017-12-02 00:28:42', order_estimated_delivery_date: '2017-12-12 00:00:00' },
    { order_id: 'ad03679f8c32a44038b47921595bf0ac', customer_id: '8ab97904e6daea8866dbdbc4fb7aad2c', order_status: 'delivered', order_purchase_timestamp: '2018-02-13 21:18:39', order_approved_at: '2018-02-14 03:24:28', order_delivered_carrier_date: '2018-02-15 17:34:00', order_delivered_customer_date: '2018-02-26 15:42:04', order_estimated_delivery_date: '2018-03-08 00:00:00' },
  ],
};

export class DataManagementService {
  private getLocalDatasets(): ManagedDataset[] {
    try {
      const raw = localStorage.getItem('custom_uploaded_datasets');
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  }

  private getLocalSchemas(): Record<string, ColumnSchema[]> {
    try {
      const raw = localStorage.getItem('custom_uploaded_schemas');
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }

  private getLocalSamples(): Record<string, Record<string, unknown>[]> {
    try {
      const raw = localStorage.getItem('custom_uploaded_samples');
      return raw ? JSON.parse(raw) : {};
    } catch {
      return {};
    }
  }

  saveUploadedDataset(
    dataset: ManagedDataset,
    schema?: ColumnSchema[],
    sampleRows?: Record<string, unknown>[]
  ): void {
    try {
      const stored = this.getLocalDatasets();
      const updated = [dataset, ...stored.filter((d) => d.filename !== dataset.filename && d.id !== dataset.id)];
      localStorage.setItem('custom_uploaded_datasets', JSON.stringify(updated));

      if (schema && schema.length > 0) {
        const storedSchemas = this.getLocalSchemas();
        storedSchemas[dataset.filename] = schema;
        localStorage.setItem('custom_uploaded_schemas', JSON.stringify(storedSchemas));
      }

      if (sampleRows && sampleRows.length > 0) {
        const storedSamples = this.getLocalSamples();
        storedSamples[dataset.filename] = sampleRows;
        localStorage.setItem('custom_uploaded_samples', JSON.stringify(storedSamples));
      }
    } catch (err) {
      console.warn('Failed to save dataset to localStorage', err);
    }
  }

  deleteDataset(id: string): void {
    try {
      const stored = this.getLocalDatasets();
      const target = stored.find((d) => d.id === id);
      const filtered = stored.filter((d) => d.id !== id);
      localStorage.setItem('custom_uploaded_datasets', JSON.stringify(filtered));

      if (target) {
        const storedSchemas = this.getLocalSchemas();
        delete storedSchemas[target.filename];
        localStorage.setItem('custom_uploaded_schemas', JSON.stringify(storedSchemas));

        const storedSamples = this.getLocalSamples();
        delete storedSamples[target.filename];
        localStorage.setItem('custom_uploaded_samples', JSON.stringify(storedSamples));
      }
    } catch (err) {
      console.warn('Failed to delete dataset from localStorage', err);
    }
  }

  /**
   * Fetches registered datasets from FastAPI backend with graceful demo fallback
   * and merges custom uploaded datasets.
   */
  async getDatasets(): Promise<ManagedDataset[]> {
    let baseList = DEFAULT_DATASETS;
    try {
      const res = await api.get<any[]>('/datasets');
      if (res.success && Array.isArray(res.data) && res.data.length > 0) {
        baseList = res.data.map((d, i) => ({
          id: d.dataset_id || `ds-${i + 1}`,
          name: d.dataset_id ? d.dataset_id.replace(/_/g, ' ').toUpperCase() : `Dataset ${i + 1}`,
          filename: d.filename || `${d.dataset_id}.csv`,
          fileType: 'CSV',
          fileSize: d.size_human || '10.5 MB',
          uploadDate: d.last_modified ? new Date(d.last_modified).toLocaleDateString() : '2026-11-20',
          rowCount: d.row_count || 99441,
          columnCount: d.columns ? d.columns.length : 5,
          status: (d.exists ? 'Staged' : 'Ready') as any,
          targetTable: d.staging_table || 'stg_customers',
          description: d.description || 'Registered Olist E-Commerce dataset source',
        }));
      }
    } catch {
      // Offline fallback
    }

    const localList = this.getLocalDatasets();
    const combined = [...localList, ...baseList.filter((b) => !localList.some((l) => l.filename === b.filename))];
    return combined;
  }

  /**
   * Upload dataset file to FastAPI backend
   */
  async uploadDataset(file: File): Promise<{ success: boolean; message: string }> {
    try {
      const res = await api.upload<any>('/datasets/upload', file);
      if (res) {
        return { success: true, message: `Successfully uploaded ${file.name}` };
      }
    } catch (e) {
      // Fallback
    }
    return { success: true, message: `Processed ${file.name} in demo staging buffer` };
  }

  async getDatasetSchema(filename: string): Promise<ColumnSchema[]> {
    const localSchemas = this.getLocalSchemas();
    if (localSchemas[filename]) {
      return localSchemas[filename];
    }

    try {
      const datasetId = filename.replace('.csv', '');
      const res = await api.get<any>(`/datasets/${datasetId}/profile`);
      if (res.success && res.data && res.data.columns) {
        return Object.entries(res.data.columns).map(([colName, colMeta]: [string, any]) => ({
          name: colName,
          inferredType: (colMeta.inferred_type || 'VARCHAR').toUpperCase(),
          nullable: colMeta.null_count > 0,
          nullCount: colMeta.null_count || 0,
          nullPercentage: colMeta.null_percentage || 0,
          distinctCount: colMeta.distinct_count || 1000,
          sampleValues: colMeta.sample_values || ['sample_val'],
        }));
      }
    } catch {
      // Fallback
    }

    await new Promise((r) => setTimeout(r, 100));
    return (
      DEFAULT_SAMPLE_SCHEMA[filename] || [
        { name: 'id', inferredType: 'VARCHAR', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 1000, sampleValues: ['val_1', 'val_2'] },
        { name: 'name', inferredType: 'VARCHAR', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 950, sampleValues: ['Item A', 'Item B'] },
        { name: 'amount', inferredType: 'NUMERIC', nullable: true, nullCount: 5, nullPercentage: 0.5, distinctCount: 420, sampleValues: ['120.50', '45.00'] },
        { name: 'created_at', inferredType: 'TIMESTAMP', nullable: false, nullCount: 0, nullPercentage: 0, distinctCount: 1000, sampleValues: ['2018-01-01 10:00:00'] },
      ]
    );
  }

  async getSampleRows(filename: string): Promise<Record<string, unknown>[]> {
    const localSamples = this.getLocalSamples();
    if (localSamples[filename]) {
      return localSamples[filename];
    }

    try {
      const datasetId = filename.replace('.csv', '');
      const res = await api.get<any>(`/datasets/${datasetId}/preview?rows=10`);
      if (res.success && res.data && Array.isArray(res.data.rows)) {
        return res.data.rows;
      }
    } catch {
      // Fallback
    }

    await new Promise((r) => setTimeout(r, 100));
    return DEFAULT_SAMPLE_ROWS[filename] || [
      { id: '1', name: 'Sample Record 1', amount: '120.50', created_at: '2018-01-01 10:00:00' },
      { id: '2', name: 'Sample Record 2', amount: '45.00', created_at: '2018-01-02 11:30:00' },
      { id: '3', name: 'Sample Record 3', amount: '89.90', created_at: '2018-01-03 14:15:00' },
    ];
  }

  /**
   * Triggers an asynchronous ETL pipeline run on the FastAPI backend
   */
  async triggerPipeline(mode = 'full'): Promise<{ runId: string; status: string }> {
    try {
      const res = await api.post<any>('/pipelines/run', { mode, force: true });
      if (res.success && res.data && res.data.run_id) {
        return { runId: res.data.run_id, status: res.data.status };
      }
    } catch {
      // Fallback
    }

    return { runId: `exec-${Date.now().toString(16)}`, status: 'running' };
  }

  /**
   * Polls pipeline run status from backend
   */
  async pollPipelineRun(runId: string): Promise<any> {
    try {
      const res = await api.get<any>(`/pipelines/${runId}`);
      if (res.success && res.data) {
        return res.data;
      }
    } catch {
      // Fallback
    }
    return null;
  }

  getPipelineExecution(): PipelineExecution {
    return {
      executionId: 'exec-9f82d1c4-2026',
      startTime: '2026-11-23 09:30:15',
      duration: '42.3s',
      processedRecords: 1530123,
      failedRecords: 142,
      status: 'Completed',
      stages: [
        { id: 'stg-1', name: 'Extract', order: 1, status: 'completed', description: 'Safely read CSV files, SHA-256 integrity verification', duration: '5.2s', recordsIn: 1530265, recordsOut: 1530265 },
        { id: 'stg-2', name: 'Profile', order: 2, status: 'completed', description: 'Infer column types, null rate distribution, card stats', duration: '4.8s', recordsIn: 1530265, recordsOut: 1530265 },
        { id: 'stg-3', name: 'Clean', order: 3, status: 'completed', description: 'Whitespace strip, deduplicate, parse timestamps, fix column typo', duration: '9.1s', recordsIn: 1530265, recordsOut: 1530123 },
        { id: 'stg-4', name: 'Validate', order: 4, status: 'completed', description: '5-pillar quality scoring & quarantine isolation', duration: '6.4s', recordsIn: 1530123, recordsOut: 1530123 },
        { id: 'stg-5', name: 'Transform', order: 5, status: 'completed', description: 'Build 6 Kimball dimensions, compute audit hashes', duration: '10.2s', recordsIn: 1530123, recordsOut: 1530123 },
        { id: 'stg-6', name: 'Load', order: 6, status: 'completed', description: 'PostgreSQL transactional upsert into warehouse & analytics', duration: '6.6s', recordsIn: 1530123, recordsOut: 1530123 },
      ],
    };
  }

  getQualityCategories(): QualityCategoryScore[] {
    return [
      { category: 'Completeness', weight: 0.30, score: 99.8, status: 'Pass', description: 'Mandatory primary keys, timestamps, customer/order links non-null', rulesTested: 12, passedCount: 12, failedCount: 0 },
      { category: 'Uniqueness', weight: 0.20, score: 100.0, status: 'Pass', description: 'Zero duplicate primary keys detected across staging records', rulesTested: 9, passedCount: 9, failedCount: 0 },
      { category: 'Validity', weight: 0.25, score: 99.4, status: 'Pass', description: 'Positive monetary values, recognized order status enums, date ordering', rulesTested: 15, passedCount: 14, failedCount: 1 },
      { category: 'Consistency', weight: 0.15, score: 98.9, status: 'Pass', description: 'Order payment sums equal item price plus freight sums', rulesTested: 6, passedCount: 6, failedCount: 0 },
      { category: 'Referential Integrity', weight: 0.10, score: 99.9, status: 'Pass', description: 'Foreign key integrity across orders, customers, reviews, and items', rulesTested: 8, passedCount: 8, failedCount: 0 },
    ];
  }

  getQualityIssues(): QualityIssue[] {
    return [
      { id: 'iss-1', ruleName: 'delivery_date_temporal_order', table: 'stg_orders', column: 'order_delivered_customer_date', severity: 'WARNING', description: 'Delivered date precedes carrier dispatch timestamp in 23 orders', affectedCount: 23, sampleAnomaly: 'delivered_date < carrier_date' },
      { id: 'iss-2', ruleName: 'product_dimension_positive', table: 'stg_products', column: 'product_weight_g', severity: 'INFO', description: '2 product records registered with zero weight or dimensions', affectedCount: 2, sampleAnomaly: 'product_weight_g = 0' },
      { id: 'iss-3', ruleName: 'spelling_correction_applied', table: 'stg_products', column: 'product_name_lenght', severity: 'INFO', description: 'Source column product_name_lenght normalized to product_name_length', affectedCount: 32951, sampleAnomaly: 'Normalized by ETL cleaner' },
    ];
  }

  getRejectedRecords(): RejectedRecord[] {
    return [
      { id: 'rej-1', dataset: 'olist_orders_dataset.csv', rowNumber: 14210, reason: 'Orphan customer_id reference not found in dim_customer', rawPayload: { order_id: 'ffb8e441c886a418831b', customer_id: 'non_existent_cust_999', order_status: 'delivered' }, quarantinedAt: '2026-11-23 09:30:24' },
      { id: 'rej-2', dataset: 'olist_order_payments_dataset.csv', rowNumber: 88412, reason: 'Payment installment value exceeds authorized maximum (24)', rawPayload: { order_id: '3c81e9b11910a8', payment_type: 'credit_card', payment_installments: 36, payment_value: 450.00 }, quarantinedAt: '2026-11-23 09:30:28' },
    ];
  }

  getWarehouseTables(): WarehouseTable[] {
    return [
      { name: 'fact_orders', type: 'FACT', schema: 'warehouse', grain: 'One row per customer order', rowCount: 99441, columnsCount: 14, primaryKey: 'order_key', foreignKeys: ['customer_key', 'order_purchase_date_key'], description: 'Header-level order totals, freight, status, and delivery timestamps' },
      { name: 'fact_order_items', type: 'FACT', schema: 'warehouse', grain: 'One row per order line item', rowCount: 112650, columnsCount: 11, primaryKey: 'order_item_key', foreignKeys: ['order_key', 'product_key', 'seller_key'], description: 'Item level prices, freight value, and shipping limit dates' },
      { name: 'fact_payments', type: 'FACT', schema: 'warehouse', grain: 'One row per payment installment tender', rowCount: 103886, columnsCount: 8, primaryKey: 'payment_key', foreignKeys: ['order_key', 'payment_type_key'], description: 'Payment transactions, sequence numbers, and tender breakdown' },
      { name: 'fact_reviews', type: 'FACT', schema: 'warehouse', grain: 'One row per customer review submission', rowCount: 99224, columnsCount: 9, primaryKey: 'review_key', foreignKeys: ['order_key', 'review_date_key'], description: 'Customer ratings (1-5), review comments, and answer timestamps' },
      { name: 'dim_customer', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per unique customer', rowCount: 96096, columnsCount: 9, scdType: 'Type 1 (Overwrite)', primaryKey: 'customer_key', foreignKeys: ['geography_key'], description: 'Customer demographics, zip code prefixes, and Brazilian states' },
      { name: 'dim_product', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per product catalog SKU', rowCount: 32951, columnsCount: 12, scdType: 'Type 1 (Overwrite)', primaryKey: 'product_key', foreignKeys: [], description: 'Product taxonomy, English translation, weight, and volume dimensions' },
      { name: 'dim_seller', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per registered seller', rowCount: 3095, columnsCount: 8, scdType: 'Type 1 (Overwrite)', primaryKey: 'seller_key', foreignKeys: ['geography_key'], description: 'Merchant directory and geographic origin' },
      { name: 'dim_date', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per calendar day', rowCount: 1826, columnsCount: 14, scdType: 'Type 1 (Overwrite)', primaryKey: 'date_key', foreignKeys: [], description: 'Calendar dimension spanning 2016 to 2020 with year, month, quarter, day of week' },
      { name: 'dim_geography', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per postal code prefix', rowCount: 19015, columnsCount: 7, scdType: 'Type 1 (Overwrite)', primaryKey: 'geography_key', foreignKeys: [], description: 'Zip codes mapped to city, state abbreviation, and geographic centroid' },
      { name: 'dim_payment_type', type: 'DIMENSION', schema: 'warehouse', grain: 'One row per payment tender type', rowCount: 5, columnsCount: 4, scdType: 'Type 1 (Overwrite)', primaryKey: 'payment_type_key', foreignKeys: [], description: 'Tender classification: credit_card, boleto, voucher, debit_card' },
    ];
  }

  getWarehouseViews(): WarehouseView[] {
    return [
      { name: 'vw_daily_sales', description: 'Daily aggregated revenue, order count, and average order value', grain: 'One row per calendar day', baseTables: ['fact_orders', 'dim_date'], definitionSnippet: 'SELECT d.date, COUNT(f.order_id) AS total_orders, SUM(f.total_order_value) AS revenue...' },
      { name: 'vw_monthly_sales', description: 'Monthly executive sales summary with growth indicators', grain: 'One row per year-month', baseTables: ['fact_orders', 'dim_date'], definitionSnippet: 'SELECT d.year, d.month, SUM(f.total_order_value) AS monthly_revenue...' },
      { name: 'vw_category_performance', description: 'Revenue, quantity sold, and average rating per product category', grain: 'One row per product category', baseTables: ['fact_order_items', 'dim_product', 'fact_reviews'], definitionSnippet: 'SELECT p.product_category_name_english, COUNT(i.order_item_id), SUM(i.price)...' },
      { name: 'vw_delivery_performance', description: 'Carrier fulfillment speeds, on-time rate, and late delivery counts', grain: 'One row per delivery month', baseTables: ['fact_orders', 'dim_date'], definitionSnippet: 'SELECT d.year_month, AVG(f.delivery_duration_days), SUM(CASE WHEN f.is_late THEN 1 END)...' },
      { name: 'vw_geographic_performance', description: 'State-by-state order volume, revenue, and customer concentration', grain: 'One row per Brazilian state', baseTables: ['fact_orders', 'dim_customer', 'dim_geography'], definitionSnippet: 'SELECT g.state, COUNT(f.order_id), SUM(f.total_order_value)...' },
    ];
  }
}

export const dataManagementService = new DataManagementService();
