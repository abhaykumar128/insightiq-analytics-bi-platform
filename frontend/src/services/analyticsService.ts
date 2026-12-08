export interface RFMSegment {
  segment: string;
  customerCount: number;
  percentage: number;
  avgMonetary: number;
  avgFrequency: number;
  recencyDays: number;
  description: string;
  color: string;
}

export interface TopProductItem {
  id: string;
  productName: string;
  category: string;
  unitsSold: number;
  revenue: number;
  avgPrice: number;
  avgRating: number;
}

export interface StateGeoMetric {
  state: string;
  stateName: string;
  region: string;
  orders: number;
  revenue: number;
  customers: number;
  avgFreight: number;
  avgDeliveryDays: number;
}

export interface KPICatalogueItem {
  id: string;
  name: string;
  category: 'SALES' | 'CUSTOMERS' | 'PRODUCTS' | 'OPERATIONS' | 'PAYMENTS' | 'REVIEWS';
  currentValue: string;
  comparisonPeriod: string;
  change: string;
  formula: string;
  sourceTables: string[];
  grain: string;
  description: string;
  limitations: string;
  sqlSnippet: string;
}

export interface ReportTemplate {
  id: string;
  title: string;
  category: 'Executive' | 'Logistics' | 'Sales' | 'Quality';
  format: 'CSV' | 'PDF' | 'EXCEL';
  frequency: string;
  description: string;
  lastGenerated: string;
}

export interface GeneratedReport {
  id: string;
  reportName: string;
  format: string;
  generatedAt: string;
  fileSize: string;
  recordCount: number;
  status: 'Ready' | 'Processing';
}

class AnalyticsService {
  getRFMSegments(): RFMSegment[] {
    return [
      { segment: 'Champions', customerCount: 14414, percentage: 15.0, avgMonetary: 345.80, avgFrequency: 2.8, recencyDays: 28, description: 'Recent high-value repeat shoppers with maximum retention propensity', color: '#10b981' },
      { segment: 'Loyal Customers', customerCount: 22102, percentage: 23.0, avgMonetary: 210.40, avgFrequency: 1.9, recencyDays: 64, description: 'Consistent marketplace buyers with regular order cycles', color: '#3b82f6' },
      { segment: 'Potential Loyalists', customerCount: 19219, percentage: 20.0, avgMonetary: 165.20, avgFrequency: 1.3, recencyDays: 92, description: 'Recent buyers with average spend; prime candidates for cross-selling', color: '#8b5cf6' },
      { segment: 'At Risk', customerCount: 16336, percentage: 17.0, avgMonetary: 198.50, avgFrequency: 1.4, recencyDays: 180, description: 'Purchased frequently in past cycles but have lapsed past 150 days', color: '#f59e0b' },
      { segment: 'Hibernating / Lost', customerCount: 24025, percentage: 25.0, avgMonetary: 92.10, avgFrequency: 1.0, recencyDays: 320, description: 'One-off historical buyers with long inactivity periods', color: '#f43f5e' },
    ];
  }

  getTopProducts(): TopProductItem[] {
    return [
      { id: 'prod-bb50f2e236', productName: 'Relógio Luxo Masculino Resistente Quartz', category: 'relogios_presentes', unitsSold: 527, revenue: 199650.00, avgPrice: 378.84, avgRating: 4.3 },
      { id: 'prod-aca2eb7d00', productName: 'Conjunto Cama Casal Percal 100% Algodão', category: 'cama_mesa_banho', unitsSold: 525, revenue: 64850.00, avgPrice: 123.52, avgRating: 4.1 },
      { id: 'prod-422879e10f', productName: 'Câmera Segurança Wi-Fi Smart 1080p', category: 'informatica_acessorios', unitsSold: 488, revenue: 98120.00, avgPrice: 201.06, avgRating: 4.4 },
      { id: 'prod-d1c4df7130', productName: 'Aparador Pelos Elétrico Portátil Bivolt', category: 'beleza_saude', unitsSold: 388, revenue: 47280.00, avgPrice: 121.85, avgRating: 4.2 },
      { id: 'prod-389d119b48', productName: 'Bolsa Feminina Couro Transversal Elegance', category: 'esporte_lazer', unitsSold: 342, revenue: 58420.00, avgPrice: 170.81, avgRating: 4.0 },
      { id: 'prod-53b36df67e', productName: 'Kit Panelas Cerâmica Antiaderente 5 Peças', category: 'utilidades_domesticas', unitsSold: 323, revenue: 84950.00, avgPrice: 263.00, avgRating: 4.5 },
      { id: 'prod-368c6e73ee', productName: 'Suporte Articulado TV 32 a 65 Polegadas', category: 'moveis_decoracao', unitsSold: 310, revenue: 39980.00, avgPrice: 128.96, avgRating: 3.9 },
    ];
  }

  getStateGeoMetrics(): StateGeoMetric[] {
    return [
      { state: 'SP', stateName: 'São Paulo', region: 'Southeast', orders: 41746, revenue: 5818987.20, customers: 40302, avgFreight: 15.15, avgDeliveryDays: 8.3 },
      { state: 'RJ', stateName: 'Rio de Janeiro', region: 'Southeast', orders: 12852, revenue: 1824095.40, customers: 12384, avgFreight: 20.98, avgDeliveryDays: 14.8 },
      { state: 'MG', stateName: 'Minas Gerais', region: 'Southeast', orders: 11635, revenue: 1595311.10, customers: 11259, avgFreight: 20.63, avgDeliveryDays: 11.5 },
      { state: 'RS', stateName: 'Rio Grande do Sul', region: 'South', orders: 5466, revenue: 770534.80, customers: 5342, avgFreight: 21.74, avgDeliveryDays: 14.8 },
      { state: 'PR', stateName: 'Paraná', region: 'South', orders: 5045, revenue: 683252.30, customers: 4923, avgFreight: 20.53, avgDeliveryDays: 11.5 },
      { state: 'BA', stateName: 'Bahia', region: 'Northeast', orders: 3380, revenue: 505613.50, customers: 3310, avgFreight: 26.36, avgDeliveryDays: 18.9 },
      { state: 'SC', stateName: 'Santa Catarina', region: 'South', orders: 3637, revenue: 505345.90, customers: 3550, avgFreight: 21.47, avgDeliveryDays: 14.5 },
      { state: 'DF', stateName: 'Distrito Federal', region: 'Central-West', orders: 2140, revenue: 301980.20, customers: 2098, avgFreight: 21.04, avgDeliveryDays: 12.5 },
      { state: 'GO', stateName: 'Goiás', region: 'Central-West', orders: 2020, revenue: 294500.10, customers: 1980, avgFreight: 22.77, avgDeliveryDays: 15.1 },
      { state: 'PE', stateName: 'Pernambuco', region: 'Northeast', orders: 1652, revenue: 262840.00, customers: 1618, avgFreight: 32.97, avgDeliveryDays: 17.8 },
    ];
  }

  getKPICatalogue(): KPICatalogueItem[] {
    return [
      {
        id: 'kpi-rev-total',
        name: 'Total Revenue (GMV)',
        category: 'SALES',
        currentValue: 'R$ 15,422,461.77',
        comparisonPeriod: 'Prior calendar cycle',
        change: '+12.4%',
        formula: 'SUM(fact_orders.total_order_value) WHERE order_status NOT IN (\'canceled\', \'unavailable\')',
        sourceTables: ['warehouse.fact_orders', 'warehouse.dim_date'],
        grain: 'One row per valid customer order',
        description: 'Gross Merchandise Value representing aggregate transaction volume across all non-canceled marketplace sales.',
        limitations: 'Does not reflect product acquisition costs (COGS) as merchant margins are proprietary to third-party sellers.',
        sqlSnippet: 'SELECT SUM(total_order_value) FROM warehouse.fact_orders WHERE order_status NOT IN (\'canceled\', \'unavailable\');',
      },
      {
        id: 'kpi-aov',
        name: 'Average Order Value (AOV)',
        category: 'SALES',
        currentValue: 'R$ 154.10',
        comparisonPeriod: 'Prior calendar cycle',
        change: '-1.8%',
        formula: 'Total Revenue / COUNT(DISTINCT order_id)',
        sourceTables: ['warehouse.fact_orders'],
        grain: 'One row per valid customer order',
        description: 'Mean monetary expenditure per completed transaction basket.',
        limitations: 'Can be skewed by extreme luxury outliers in Watches and Computer Accessories.',
        sqlSnippet: 'SELECT ROUND(AVG(total_order_value)::numeric, 2) AS aov FROM warehouse.fact_orders WHERE order_status NOT IN (\'canceled\', \'unavailable\');',
      },
      {
        id: 'kpi-rep-cust',
        name: 'Repeat Customer Rate',
        category: 'CUSTOMERS',
        currentValue: '3.1%',
        comparisonPeriod: 'Prior calendar cycle',
        change: '+0.2%',
        formula: 'COUNT(DISTINCT customers with orders >= 2) / COUNT(DISTINCT customer_unique_id)',
        sourceTables: ['warehouse.fact_orders', 'warehouse.dim_customer'],
        grain: 'Customer unique identifier',
        description: 'Proportion of buyers who made 2 or more distinct purchases across their lifetime history.',
        limitations: 'Olist is an aggregated marketplace seller intermediary; brand loyalty is split among disparate merchants.',
        sqlSnippet: 'SELECT ROUND(100.0 * COUNT(CASE WHEN order_count > 1 THEN 1 END) / COUNT(*), 2) FROM (SELECT customer_unique_id, COUNT(*) AS order_count FROM warehouse.fact_orders JOIN warehouse.dim_customer USING(customer_key) GROUP BY 1) sub;',
      },
      {
        id: 'kpi-late-deliv',
        name: 'Late Delivery Rate',
        category: 'OPERATIONS',
        currentValue: '7.9%',
        comparisonPeriod: 'Prior calendar cycle',
        change: '-1.2% (Improvement)',
        formula: 'COUNT(orders WHERE delivered_customer_date > estimated_delivery_date) / COUNT(delivered orders)',
        sourceTables: ['warehouse.fact_orders'],
        grain: 'Delivered customer orders',
        description: 'Percentage of fulfillment journeys where carrier handover exceeded the SLA commitment date shown to the buyer.',
        limitations: 'Excludes orders where customer delivery confirmation is null (in transit or lost).',
        sqlSnippet: 'SELECT ROUND(100.0 * SUM(CASE WHEN is_late THEN 1 ELSE 0 END) / COUNT(*), 2) FROM warehouse.fact_orders WHERE order_status = \'delivered\';',
      },
      {
        id: 'kpi-rev-score',
        name: 'Average Review Score',
        category: 'REVIEWS',
        currentValue: '4.09 / 5.0',
        comparisonPeriod: 'Prior calendar cycle',
        change: '+0.4',
        formula: 'AVG(fact_reviews.review_score)',
        sourceTables: ['warehouse.fact_reviews'],
        grain: 'Submitted review event',
        description: 'Arithmetic mean of 1 to 5 star customer satisfaction surveys submitted following delivery completion.',
        limitations: 'Non-responders (~10% of customers) do not submit reviews; dissatisfied buyers have higher response propensity.',
        sqlSnippet: 'SELECT ROUND(AVG(review_score)::numeric, 2) FROM warehouse.fact_reviews;',
      },
      {
        id: 'kpi-freight-ratio',
        name: 'Freight Value Ratio',
        category: 'OPERATIONS',
        currentValue: '16.2%',
        comparisonPeriod: 'Prior calendar cycle',
        change: '-0.3%',
        formula: 'SUM(total_freight_value) / SUM(total_order_value)',
        sourceTables: ['warehouse.fact_orders'],
        grain: 'Valid customer orders',
        description: 'Proportion of total customer expenditure allocated toward shipping and carrier postage.',
        limitations: 'Varies substantially by geography; North/Northeast states experience up to 35% freight cost ratios.',
        sqlSnippet: 'SELECT ROUND(100.0 * SUM(total_freight_value) / SUM(total_order_value), 2) FROM warehouse.fact_orders;',
      },
    ];
  }

  getReportTemplates(): ReportTemplate[] {
    return [
      { id: 'rep-1', title: 'Executive Monthly Business Review (MBR)', category: 'Executive', format: 'PDF', frequency: 'Monthly', description: 'Comprehensive GMV performance, AOV, order volume trends, and category contribution', lastGenerated: '2026-11-20 18:00' },
      { id: 'rep-2', title: 'Carrier SLA & Fulfillment Logistics Audit', category: 'Logistics', format: 'PDF', frequency: 'Weekly', description: 'State-by-state transit times, on-time delivery rates, and late delivery diagnostics', lastGenerated: '2026-11-22 08:30' },
      { id: 'rep-3', title: 'Product Category Sales & Revenue Breakdown', category: 'Sales', format: 'CSV', frequency: 'Daily', description: 'Raw extract of category quantities sold, item pricing, and revenue share', lastGenerated: '2026-11-23 06:00' },
      { id: 'rep-4', title: 'Data Quality & Quarantine Integrity Report', category: 'Quality', format: 'CSV', frequency: 'Daily', description: '5-pillar scorecards, null rate audits, and quarantined rejection logs', lastGenerated: '2026-11-23 09:30' },
    ];
  }

  getDownloadHistory(): GeneratedReport[] {
    return [
      { id: 'hist-1', reportName: 'Executive_MBR_2026_Q4.pdf', format: 'PDF', generatedAt: '2026-11-20 18:00', fileSize: '2.4 MB', recordCount: 99441, status: 'Ready' },
      { id: 'hist-2', reportName: 'Category_Sales_Extract_20261123.csv', format: 'CSV', generatedAt: '2026-11-23 06:00', fileSize: '850 KB', recordCount: 112650, status: 'Ready' },
      { id: 'hist-3', reportName: 'Data_Quality_Diagnostics_20261123.json', format: 'JSON', generatedAt: '2026-11-23 09:30', fileSize: '120 KB', recordCount: 1530123, status: 'Ready' },
    ];
  }
}

export const analyticsService = new AnalyticsService();
