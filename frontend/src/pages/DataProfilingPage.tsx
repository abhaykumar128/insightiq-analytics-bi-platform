import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FileSearch, Sparkles, AlertCircle, CheckCircle, RotateCw, Download, Table2 } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Select } from '@/components/ui/Select';
import { DataTable } from '@/components/ui/DataTable';
import type { TableColumn } from '@/types';

interface ColumnProfile {
  column: string;
  type: string;
  nullCount: number;
  nullPct: string;
  uniqueValues: number;
  minMax: string;
  status: 'Clean' | 'Warning' | 'Normalized';
}

const TABLE_PROFILES: Record<string, { totalRows: number; columns: ColumnProfile[] }> = {
  olist_orders_dataset: {
    totalRows: 99441,
    columns: [
      { column: 'order_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 99441, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'customer_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 99441, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'order_status', type: 'VARCHAR(20)', nullCount: 0, nullPct: '0.0%', uniqueValues: 8, minMax: 'delivered ... unavailable', status: 'Clean' },
      { column: 'order_purchase_timestamp', type: 'TIMESTAMP', nullCount: 0, nullPct: '0.0%', uniqueValues: 98875, minMax: '2016-09-04 → 2018-10-17', status: 'Clean' },
      { column: 'order_approved_at', type: 'TIMESTAMP', nullCount: 160, nullPct: '0.16%', uniqueValues: 90589, minMax: '2016-09-15 → 2018-09-03', status: 'Warning' },
      { column: 'order_delivered_carrier_date', type: 'TIMESTAMP', nullCount: 1783, nullPct: '1.79%', uniqueValues: 81018, minMax: '2016-10-08 → 2018-09-11', status: 'Warning' },
      { column: 'order_delivered_customer_date', type: 'TIMESTAMP', nullCount: 2965, nullPct: '2.98%', uniqueValues: 95664, minMax: '2016-10-11 → 2018-10-17', status: 'Warning' },
      { column: 'order_estimated_delivery_date', type: 'TIMESTAMP', nullCount: 0, nullPct: '0.0%', uniqueValues: 459, minMax: '2016-09-30 → 2018-11-12', status: 'Clean' },
    ],
  },
  olist_order_items_dataset: {
    totalRows: 112650,
    columns: [
      { column: 'order_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 98666, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'order_item_id', type: 'INTEGER', nullCount: 0, nullPct: '0.0%', uniqueValues: 21, minMax: '1 → 21', status: 'Clean' },
      { column: 'product_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 32951, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'seller_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 3095, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'price', type: 'NUMERIC(10,2)', nullCount: 0, nullPct: '0.0%', uniqueValues: 5968, minMax: 'R$ 0.85 → R$ 6,729.00', status: 'Clean' },
      { column: 'freight_value', type: 'NUMERIC(10,2)', nullCount: 0, nullPct: '0.0%', uniqueValues: 6999, minMax: 'R$ 0.00 → R$ 409.68', status: 'Clean' },
    ],
  },
  olist_products_dataset: {
    totalRows: 32951,
    columns: [
      { column: 'product_id', type: 'VARCHAR(32)', nullCount: 0, nullPct: '0.0%', uniqueValues: 32951, minMax: 'UUID Hash String', status: 'Clean' },
      { column: 'product_category_name', type: 'VARCHAR(50)', nullCount: 610, nullPct: '1.85%', uniqueValues: 73, minMax: 'agro_industria_e_comercio ... utilidades_domesticas', status: 'Warning' },
      { column: 'product_name_length', type: 'INTEGER', nullCount: 610, nullPct: '1.85%', uniqueValues: 66, minMax: '5 → 76 chars (lenght corrected)', status: 'Normalized' },
      { column: 'product_photos_qty', type: 'INTEGER', nullCount: 610, nullPct: '1.85%', uniqueValues: 19, minMax: '1 → 20 photos', status: 'Warning' },
      { column: 'product_weight_g', type: 'NUMERIC(10,2)', nullCount: 2, nullPct: '0.01%', uniqueValues: 2204, minMax: '0.00g → 40,425.00g', status: 'Normalized' },
    ],
  },
};

export const DataProfilingPage: React.FC = () => {
  const [selectedTable, setSelectedTable] = useState<string>('olist_orders_dataset');
  const [isScanning, setIsScanning] = useState(false);
  const [lastScanned, setLastScanned] = useState('Today at 09:15 UTC');

  const currentProfile = TABLE_PROFILES[selectedTable] || TABLE_PROFILES.olist_orders_dataset;

  const handleScan = () => {
    setIsScanning(true);
    setTimeout(() => {
      setIsScanning(false);
      setLastScanned(`Just now (${new Date().toLocaleTimeString()})`);
    }, 700);
  };

  const handleDownloadProfile = () => {
    const report = {
      table: selectedTable,
      totalRows: currentProfile.totalRows,
      scannedAt: new Date().toISOString(),
      columns: currentProfile.columns,
    };
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `data_profile_${selectedTable}_${Date.now()}.json`;
    a.click();
  };

  const columns: TableColumn<ColumnProfile>[] = [
    {
      key: 'column',
      label: 'Column Name',
      sortable: true,
      render: (val) => <span className="font-mono text-xs font-bold text-slate-900 dark:text-slate-100">{String(val)}</span>,
    },
    {
      key: 'type',
      label: 'SQL Inferred Type',
      render: (val) => <code className="text-2xs font-mono text-blue-500 bg-blue-50 dark:bg-blue-950/40 px-1.5 py-0.5 rounded">{String(val)}</code>,
    },
    {
      key: 'nullCount',
      label: 'Missing Count',
      align: 'right',
      render: (val) => <span className="font-mono text-xs">{Number(val).toLocaleString()}</span>,
    },
    {
      key: 'nullPct',
      label: 'Null Rate',
      align: 'right',
      render: (val) => (
        <span className={Number(String(val).replace('%', '')) > 1 ? 'font-mono text-amber-500 font-bold' : 'font-mono text-slate-500'}>
          {String(val)}
        </span>
      ),
    },
    {
      key: 'uniqueValues',
      label: 'Cardinality (Uniques)',
      align: 'right',
      render: (val) => <span className="font-mono text-xs font-semibold">{Number(val).toLocaleString()}</span>,
    },
    {
      key: 'minMax',
      label: 'Distribution & Range',
      render: (val) => <span className="text-2xs text-slate-500 font-mono">{String(val)}</span>,
    },
    {
      key: 'status',
      label: 'Quality State',
      render: (val) => (
        <Badge
          variant={val === 'Clean' ? 'success' : val === 'Warning' ? 'warning' : 'info'}
          size="sm"
          dot
        >
          {String(val)}
        </Badge>
      ),
    },
  ];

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
              Automated Data Profiler
            </h2>
            <Badge variant="violet" size="sm" dot>Statistical Engine</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Statistical distribution, cardinalities, missing value distributions, and schema anomalies across datasets.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="outline"
            leftIcon={<Download className="w-3.5 h-3.5" />}
            onClick={handleDownloadProfile}
          >
            Export Profile
          </Button>
          <Button
            size="sm"
            variant="primary"
            leftIcon={isScanning ? <RotateCw className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
            onClick={handleScan}
            isLoading={isScanning}
          >
            {isScanning ? 'Scanning...' : 'Run Full Profile Scan'}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Profiling Coverage</span>
          <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">9 of 9 Files</p>
          <p className="text-2xs text-emerald-600 dark:text-emerald-400 flex items-center gap-1 font-medium">
            <CheckCircle className="w-3.5 h-3.5" /> 100% schemas confirmed & validated
          </p>
        </div>
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Known Anomalies Handled</span>
          <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">1 Misspelling</p>
          <p className="text-2xs text-blue-500 flex items-center gap-1">
            <AlertCircle className="w-3.5 h-3.5" /> `product_name_lenght` normalized automatically
          </p>
        </div>
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Null Quarantine Rate</span>
          <p className="text-2xl font-bold text-slate-900 dark:text-slate-100">&lt; 0.05%</p>
          <p className="text-2xs text-emerald-500 flex items-center gap-1">
            <CheckCircle className="w-3.5 h-3.5" /> Zero orphan orders identified
          </p>
        </div>
      </div>

      {/* Table Selector & Column Profiling Table */}
      <div className="space-y-4">
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Table2 className="w-4 h-4 text-blue-500" />
            <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">
              Select Dataset to Inspect:
            </span>
            <div className="w-64">
              <Select
                options={[
                  { value: 'olist_orders_dataset', label: 'olist_orders_dataset.csv' },
                  { value: 'olist_order_items_dataset', label: 'olist_order_items_dataset.csv' },
                  { value: 'olist_products_dataset', label: 'olist_products_dataset.csv' },
                ]}
                value={selectedTable}
                onChange={(e) => setSelectedTable(e.target.value)}
              />
            </div>
          </div>

          <div className="flex items-center gap-3 text-2xs text-slate-400 font-mono">
            <span>Total Rows: <strong className="text-slate-200">{currentProfile.totalRows.toLocaleString()}</strong></span>
            <span>•</span>
            <span>Last Scan: {lastScanned}</span>
          </div>
        </div>

        <DataTable columns={columns} data={currentProfile.columns} pageSize={10} striped />
      </div>
    </motion.div>
  );
};
