export type PipelineNodeStatus = 'idle' | 'processing' | 'completed' | 'failed' | 'warning';

export interface Pipeline3DNode {
  id: string;
  name: string;
  stageName: string;
  order: number;
  position: [number, number, number];
  status: PipelineNodeStatus;
  description: string;
  recordsProcessed: number;
  duration: string;
  technology: string;
  stageDetails: string[];
}

export const PIPELINE_NODES: Pipeline3DNode[] = [
  {
    id: 'node-raw',
    name: 'Raw Data Sources',
    stageName: 'Source Files',
    order: 1,
    position: [-10.5, 0, 0],
    status: 'completed',
    description: '9 Brazilian E-Commerce CSV source files (115.1 MB raw tabular data)',
    recordsProcessed: 1530265,
    duration: '0.0s (Snapshot)',
    technology: 'CSV, SHA-256 Checksum',
    stageDetails: ['olist_orders_dataset.csv', 'olist_order_items_dataset.csv', 'olist_customers_dataset.csv', '6 additional tables'],
  },
  {
    id: 'node-extract',
    name: 'Extraction Engine',
    stageName: 'Ingestion & Schema Check',
    order: 2,
    position: [-7.5, 1.2, 0],
    status: 'completed',
    description: 'Safe chunked stream extraction with schema contract validation and corruption detection',
    recordsProcessed: 1530265,
    duration: '5.2s',
    technology: 'Python 3.13, Pandas Chunked Streaming',
    stageDetails: ['File existence verification', 'SHA-256 hash validation', 'Zero byte anomaly quarantine'],
  },
  {
    id: 'node-clean',
    name: 'Data Cleaning Engine',
    stageName: 'Sanitization & Casting',
    order: 3,
    position: [-4.5, -0.8, 0],
    status: 'completed',
    description: 'Whitespace stripping, deduplication, datetime parsing, and misspelling normalization',
    recordsProcessed: 1530123,
    duration: '9.1s',
    technology: 'Pandas Regex, Custom Deduplicator',
    stageDetails: ['product_name_lenght corrected', '142 invalid primary key rows isolated', 'ISO-8601 timestamps standardized'],
  },
  {
    id: 'node-validate',
    name: 'Validation Engine',
    stageName: '5-Pillar Quality Checks',
    order: 4,
    position: [-1.5, 1.2, 0],
    status: 'completed',
    description: 'Automated 5-pillar statistical data validation with weighted composite scoring (99.6% Grade A+)',
    recordsProcessed: 1530123,
    duration: '6.4s',
    technology: 'Statistical Quality Engine',
    stageDetails: ['Completeness: 99.8%', 'Uniqueness: 100.0%', 'Validity: 99.4%', 'Consistency: 98.9%', 'Ref Integrity: 99.9%'],
  },
  {
    id: 'node-warehouse',
    name: 'PostgreSQL Warehouse',
    stageName: 'Relational Star Schema',
    order: 5,
    position: [1.5, -0.8, 0],
    status: 'completed',
    description: 'Centralized relational warehouse housing staging tables, 4 facts, and 6 dimensions with surrogate keys',
    recordsProcessed: 1530123,
    duration: '6.6s',
    technology: 'PostgreSQL 16, B-Tree Indexes',
    stageDetails: ['fact_orders, fact_order_items', 'dim_customer, dim_product, dim_seller', 'Surrogate key generation'],
  },
  {
    id: 'node-sql',
    name: 'SQL Transformation Layer',
    stageName: 'Dimensional Aggregations',
    order: 6,
    position: [4.5, 1.2, 0],
    status: 'completed',
    description: 'Materialized transformation layer enforcing double-counting prevention and grain segregation',
    recordsProcessed: 1530123,
    duration: '10.2s',
    technology: 'PostgreSQL SQL, Async SQLAlchemy',
    stageDetails: ['Anti-double-counting grain separation', 'Order status exclusion of canceled items', 'Daily/Monthly rollup views'],
  },
  {
    id: 'node-kpi',
    name: 'KPI Analytics Engine',
    stageName: 'Standardized Metrics',
    order: 7,
    position: [7.5, -0.8, 0],
    status: 'completed',
    description: 'Catalogued metric derivations for GMV, AOV, on-time delivery SLA, and repeat buyer rates',
    recordsProcessed: 99441,
    duration: '4.8s',
    technology: 'Standardized KPI Views',
    stageDetails: ['kpi_sales_daily, kpi_sales_monthly', 'kpi_operational_delivery', 'kpi_customer_cohorts'],
  },
  {
    id: 'node-powerbi',
    name: 'Power BI & Reporting',
    stageName: 'Executive Semantic Layer',
    order: 8,
    position: [10.5, 0, 0],
    status: 'completed',
    description: 'Executive reporting layer delivering automated dashboards, PDF reports, and semantic DAX models',
    recordsProcessed: 99441,
    duration: '2.1s',
    technology: 'Power BI / DirectQuery / React Dashboard',
    stageDetails: ['Executive MBR Deck', 'Carrier SLA Audit', 'Interactive Web Application'],
  },
];

export const STATUS_COLORS: Record<PipelineNodeStatus, string> = {
  idle: '#64748b',
  processing: '#3b82f6',
  completed: '#10b981',
  failed: '#ef4444',
  warning: '#f59e0b',
};
