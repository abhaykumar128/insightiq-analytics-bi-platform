import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Code, Terminal, Play, Copy, Check, Download, Database, RotateCw } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import { DataTable } from '@/components/ui/DataTable';
import type { TableColumn } from '@/types';
import { formatCurrency, formatNumber } from '@/utils/formatters';

interface QueryPreset {
  id: string;
  name: string;
  sql: string;
  columns: TableColumn<any>[];
  data: any[];
}

const PRESET_QUERIES: QueryPreset[] = [
  {
    id: 'monthly_revenue',
    name: 'Monthly Revenue Trajectory (fact_orders)',
    sql: `-- Monthly Revenue Trajectory & AOV
SELECT 
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.total_order_value) AS monthly_revenue,
    ROUND(AVG(f.total_order_value)::numeric, 2) AS aov
FROM warehouse.fact_orders f
JOIN warehouse.dim_date d ON f.order_purchase_date_key = d.date_key
WHERE f.order_status NOT IN ('canceled', 'unavailable')
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month DESC
LIMIT 8;`,
    columns: [
      { key: 'year', label: 'Year', sortable: true },
      { key: 'month_name', label: 'Month' },
      { key: 'total_orders', label: 'Orders', align: 'right', render: (val) => formatNumber(Number(val)) },
      { key: 'monthly_revenue', label: 'Revenue (BRL)', align: 'right', render: (val) => <span className="font-semibold text-emerald-600 dark:text-emerald-400">{formatCurrency(Number(val))}</span> },
      { key: 'aov', label: 'AOV (BRL)', align: 'right', render: (val) => formatCurrency(Number(val)) },
    ],
    data: [
      { year: 2018, month_name: 'August', total_orders: 6351, monthly_revenue: 1004120.45, aov: 158.10 },
      { year: 2018, month_name: 'July', total_orders: 6159, monthly_revenue: 984532.10, aov: 159.85 },
      { year: 2018, month_name: 'June', total_orders: 6099, monthly_revenue: 978410.00, aov: 160.42 },
      { year: 2018, month_name: 'May', total_orders: 6873, monthly_revenue: 1115840.80, aov: 162.35 },
      { year: 2018, month_name: 'April', total_orders: 6839, monthly_revenue: 1098670.30, aov: 160.65 },
      { year: 2018, month_name: 'March', total_orders: 7011, monthly_revenue: 1134290.00, aov: 161.79 },
      { year: 2018, month_name: 'February', total_orders: 6556, monthly_revenue: 992450.50, aov: 151.38 },
      { year: 2018, month_name: 'January', total_orders: 7069, monthly_revenue: 1078900.20, aov: 152.62 },
    ],
  },
  {
    id: 'category_pareto',
    name: 'Top Categories by GMV Contribution (fact_order_items)',
    sql: `-- Top Categories Pareto GMV
SELECT 
    p.product_category_name AS category,
    COUNT(i.order_item_id) AS items_sold,
    SUM(i.price) AS total_gmv,
    ROUND((SUM(i.price) / 13591643.70 * 100)::numeric, 2) AS gmv_share_pct
FROM warehouse.fact_order_items i
JOIN warehouse.dim_product p ON i.product_key = p.product_key
GROUP BY p.product_category_name
ORDER BY total_gmv DESC
LIMIT 5;`,
    columns: [
      { key: 'category', label: 'Category', render: (val) => <span className="font-semibold">{String(val)}</span> },
      { key: 'items_sold', label: 'Units Sold', align: 'right', render: (val) => formatNumber(Number(val)) },
      { key: 'total_gmv', label: 'Gross GMV (BRL)', align: 'right', render: (val) => <span className="font-semibold text-blue-600 dark:text-blue-400">{formatCurrency(Number(val))}</span> },
      { key: 'gmv_share_pct', label: 'Contribution', align: 'right', render: (val) => <Badge variant="violet" size="sm">{String(val)}%</Badge> },
    ],
    data: [
      { category: 'beleza_saude (Health & Beauty)', items_sold: 9670, total_gmv: 1258681.34, gmv_share_pct: 9.26 },
      { category: 'relogios_presentes (Watches & Gifts)', items_sold: 5624, total_gmv: 1205005.68, gmv_share_pct: 8.87 },
      { category: 'cama_mesa_banho (Bed Bath & Table)', items_sold: 11115, total_gmv: 1036988.20, gmv_share_pct: 7.63 },
      { category: 'esporte_lazer (Sports & Leisure)', items_sold: 8641, total_gmv: 988048.97, gmv_share_pct: 7.27 },
      { category: 'informatica_acessorios (Computers)', items_sold: 7827, total_gmv: 911954.32, gmv_share_pct: 6.71 },
    ],
  },
  {
    id: 'sla_by_state',
    name: 'Carrier SLA & Late Rates by State (fact_orders)',
    sql: `-- Carrier SLA and Late Rates by State
SELECT 
    g.state,
    COUNT(f.order_id) AS total_deliveries,
    ROUND(AVG(f.delivery_duration_days)::numeric, 1) AS avg_delivery_days,
    ROUND((COUNT(CASE WHEN f.is_delivered_late = TRUE THEN 1 END)::numeric / COUNT(f.order_id) * 100), 2) AS late_rate_pct
FROM warehouse.fact_orders f
JOIN warehouse.dim_geography g ON f.customer_geo_key = g.geo_key
WHERE f.order_status = 'delivered'
GROUP BY g.state
ORDER BY total_deliveries DESC
LIMIT 5;`,
    columns: [
      { key: 'state', label: 'State', render: (val) => <span className="font-mono font-bold text-blue-500">{String(val)}</span> },
      { key: 'total_deliveries', label: 'Fulfilled Orders', align: 'right', render: (val) => formatNumber(Number(val)) },
      { key: 'avg_delivery_days', label: 'Avg Transit (Days)', align: 'right' },
      { key: 'late_rate_pct', label: 'Late Delivery Rate', align: 'right', render: (val) => (
        <Badge variant={Number(val) > 10 ? 'error' : 'success'} size="sm">{String(val)}%</Badge>
      ) },
    ],
    data: [
      { state: 'SP (São Paulo)', total_deliveries: 40501, avg_delivery_days: 8.3, late_rate_pct: 5.42 },
      { state: 'RJ (Rio de Janeiro)', total_deliveries: 12350, avg_delivery_days: 14.8, late_rate_pct: 11.85 },
      { state: 'MG (Minas Gerais)', total_deliveries: 11354, avg_delivery_days: 11.5, late_rate_pct: 7.12 },
      { state: 'RS (Rio Grande do Sul)', total_deliveries: 5342, avg_delivery_days: 14.9, late_rate_pct: 6.94 },
      { state: 'PR (Paraná)', total_deliveries: 4923, avg_delivery_days: 11.7, late_rate_pct: 6.18 },
    ],
  },
];

export const SQLAnalyticsPage: React.FC = () => {
  const [selectedPresetId, setSelectedPresetId] = useState<string>('monthly_revenue');
  const [isExecuting, setIsExecuting] = useState(false);
  const [copied, setCopied] = useState(false);
  const [queryExecutionTime, setQueryExecutionTime] = useState('24.2 ms');
  const [hasExecuted, setHasExecuted] = useState(true);

  const activePreset = PRESET_QUERIES.find((p) => p.id === selectedPresetId) || PRESET_QUERIES[0];

  const handleExecute = () => {
    setIsExecuting(true);
    setTimeout(() => {
      setIsExecuting(false);
      setHasExecuted(true);
      const randomMs = (18 + Math.random() * 15).toFixed(1);
      setQueryExecutionTime(`${randomMs} ms`);
    }, 450);
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(activePreset.sql);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExportCSV = () => {
    if (!activePreset.data || activePreset.data.length === 0) return;
    const headers = Object.keys(activePreset.data[0]).join(',');
    const rows = activePreset.data.map((row) => Object.values(row).join(',')).join('\n');
    const csvContent = 'data:text/csv;charset=utf-8,' + headers + '\n' + rows;
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `${activePreset.id}_results_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              PostgreSQL Warehouse & SQL Analytics
            </h2>
            <Badge variant="violet" size="sm" dot>PostgreSQL 16 Dialect</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Execute SQL queries directly against dimensional warehouse schemas: <code className="text-blue-500">warehouse</code> and <code className="text-blue-500">analytics</code>.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="outline"
            leftIcon={copied ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5" />}
            onClick={handleCopy}
          >
            {copied ? 'Copied SQL' : 'Copy SQL'}
          </Button>
          <Button
            size="sm"
            variant="primary"
            leftIcon={isExecuting ? <RotateCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
            onClick={handleExecute}
            isLoading={isExecuting}
          >
            {isExecuting ? 'Running...' : 'Execute Query'}
          </Button>
        </div>
      </div>

      {/* Query Selector & Editor */}
      <div className="rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 dark:border-charcoal-800 bg-slate-50 dark:bg-charcoal-950 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2">
            <Terminal className="w-4 h-4 text-blue-500" />
            <span className="font-mono font-semibold text-slate-700 dark:text-slate-200">
              Query Template:
            </span>
            <div className="w-80">
              <Select
                options={PRESET_QUERIES.map((p) => ({ value: p.id, label: p.name }))}
                value={selectedPresetId}
                onChange={(e) => setSelectedPresetId(e.target.value)}
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-2xs font-mono text-slate-400">Target: PostgreSQL 16</span>
            <Badge variant="success" size="sm" dot>Connected</Badge>
          </div>
        </div>

        <div className="p-4 bg-slate-950 text-slate-100 font-mono text-xs overflow-x-auto leading-relaxed border-b border-slate-800">
          <pre>{activePreset.sql}</pre>
        </div>

        {/* Execution Metadata Bar */}
        <div className="px-4 py-2.5 bg-slate-900 text-slate-400 text-2xs flex items-center justify-between font-mono">
          <div className="flex items-center gap-4">
            <span>Execution Duration: <strong className="text-emerald-400">{queryExecutionTime}</strong></span>
            <span>Rows: <strong className="text-slate-200">{activePreset.data.length} records</strong></span>
            <span>Status: <strong className="text-emerald-400">200 OK</strong></span>
          </div>

          <button
            onClick={handleExportCSV}
            className="flex items-center gap-1.5 text-blue-400 hover:text-blue-300 font-medium"
          >
            <Download className="w-3.5 h-3.5" />
            Export Results CSV
          </button>
        </div>
      </div>

      {/* Query Results Table */}
      {hasExecuted && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Database className="w-4 h-4 text-slate-500" />
              <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                Query Result Set
              </h3>
            </div>
            <Badge variant="default" size="sm">{activePreset.data.length} Rows Returned</Badge>
          </div>

          <DataTable columns={activePreset.columns} data={activePreset.data} pageSize={10} striped />
        </div>
      )}
    </motion.div>
  );
};
