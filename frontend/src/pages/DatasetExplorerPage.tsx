import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  FileSearch,
  Database,
  Hash,
  AlertTriangle,
  CheckCircle2,
  Table as TableIcon,
  Layers,
} from 'lucide-react';
import { DataTable } from '@/components/ui/DataTable';
import { Badge } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import {
  dataManagementService,
  type ColumnSchema,
} from '@/services/dataManagementService';
import type { TableColumn } from '@/types';
import { formatNumber } from '@/utils/formatters';

export const DatasetExplorerPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const fileParam = searchParams.get('file') || 'olist_orders_dataset.csv';

  const [selectedFile, setSelectedFile] = useState(fileParam);
  const [datasetsList, setDatasetsList] = useState<any[]>([]);
  const [schema, setSchema] = useState<ColumnSchema[]>([]);
  const [sampleRows, setSampleRows] = useState<Record<string, unknown>[]>([]);
  const [activeTab, setActiveTab] = useState<'schema' | 'sample'>('schema');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    dataManagementService.getDatasets().then((list) => {
      setDatasetsList(list);
    });
  }, []);

  useEffect(() => {
    const currentParam = searchParams.get('file');
    if (currentParam && currentParam !== selectedFile) {
      setSelectedFile(currentParam);
    }
  }, [searchParams]);

  const fileOptions =
    datasetsList.length > 0
      ? datasetsList.map((d) => ({
          value: d.filename,
          label: `${d.name} (${d.filename})`,
        }))
      : [
          { value: 'olist_orders_dataset.csv', label: 'Orders Dataset (olist_orders_dataset.csv)' },
          { value: 'olist_customers_dataset.csv', label: 'Customers Dataset (olist_customers_dataset.csv)' },
          { value: 'olist_order_items_dataset.csv', label: 'Order Items Dataset (olist_order_items_dataset.csv)' },
          { value: 'olist_products_dataset.csv', label: 'Products Dataset (olist_products_dataset.csv)' },
          { value: 'olist_order_payments_dataset.csv', label: 'Payments Dataset (olist_order_payments_dataset.csv)' },
          { value: 'olist_order_reviews_dataset.csv', label: 'Reviews Dataset (olist_order_reviews_dataset.csv)' },
          { value: 'olist_sellers_dataset.csv', label: 'Sellers Dataset (olist_sellers_dataset.csv)' },
          { value: 'olist_geolocation_dataset.csv', label: 'Geolocation Dataset (olist_geolocation_dataset.csv)' },
        ];

  const loadDatasetDetails = async (filename: string) => {
    setIsLoading(true);
    const [sc, rows] = await Promise.all([
      dataManagementService.getDatasetSchema(filename),
      dataManagementService.getSampleRows(filename),
    ]);
    setSchema(sc);
    setSampleRows(rows);
    setIsLoading(false);
  };

  useEffect(() => {
    loadDatasetDetails(selectedFile);
  }, [selectedFile]);

  const handleFileChange = (newFile: string) => {
    setSelectedFile(newFile);
    setSearchParams({ file: newFile });
  };

  const schemaColumns: TableColumn<ColumnSchema>[] = [
    {
      key: 'name',
      label: 'Column Identifier',
      sortable: true,
      render: (val) => <span className="font-mono text-xs font-semibold">{String(val)}</span>,
    },
    {
      key: 'inferredType',
      label: 'Inferred Data Type',
      sortable: true,
      render: (val) => (
        <span className="font-mono text-2xs px-1.5 py-0.5 rounded bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 font-semibold">
          {String(val)}
        </span>
      ),
    },
    {
      key: 'nullable',
      label: 'Nullable',
      render: (val) => (
        <Badge variant={val ? 'warning' : 'success'} size="sm">
          {val ? 'Yes (Nullable)' : 'No (Required)'}
        </Badge>
      ),
    },
    {
      key: 'nullCount',
      label: 'Missing Count',
      align: 'right',
      sortable: true,
      render: (val) => <span className="font-mono text-xs">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'nullPercentage',
      label: 'Null %',
      align: 'right',
      sortable: true,
      render: (val) => {
        const num = Number(val);
        return (
          <span className={`font-mono text-xs ${num > 0 ? 'text-amber-500 font-semibold' : 'text-slate-400'}`}>
            {num.toFixed(2)}%
          </span>
        );
      },
    },
    {
      key: 'distinctCount',
      label: 'Distinct Values',
      align: 'right',
      sortable: true,
      render: (val) => <span className="font-mono text-xs">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'sampleValues',
      label: 'Sample Values',
      render: (val) => {
        const arr = Array.isArray(val) ? val : [];
        return (
          <div className="flex gap-1 flex-wrap">
            {arr.map((s, idx) => (
              <span key={idx} className="text-2xs font-mono bg-slate-100 dark:bg-charcoal-800 text-slate-600 dark:text-slate-300 px-1 py-0.5 rounded">
                {String(s)}
              </span>
            ))}
          </div>
        );
      },
    },
  ];

  // Dynamic sample data columns from row keys
  const sampleDataColumns: TableColumn<Record<string, unknown>>[] =
    sampleRows.length > 0
      ? Object.keys(sampleRows[0]).map((key) => ({
          key,
          label: key,
          render: (val) => <span className="font-mono text-2xs">{String(val ?? 'NULL')}</span>,
        }))
      : [];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            Dataset Explorer & Statistical Schema
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Examine column data types, null rate distributions, cardinalities, and sample row payloads.
          </p>
        </div>

        <div className="w-full sm:w-80">
          <Select
            options={fileOptions}
            value={selectedFile}
            onChange={(e) => handleFileChange(e.target.value)}
          />
        </div>
      </div>

      {/* Metric Cards Banner */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Total Rows</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">99,441</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Total Columns</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">{schema.length} Fields</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Estimated Duplicates</span>
          <p className="text-xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">0 (0.0%)</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Primary Key Quality</span>
          <p className="text-xl font-bold text-blue-600 dark:text-blue-400 mt-1">100% Unique</p>
        </div>
      </div>

      {/* Tab Switcher */}
      <div className="flex border-b border-slate-200 dark:border-charcoal-800 gap-4">
        <button
          onClick={() => setActiveTab('schema')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'schema'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Column Schema & Null Diagnostics
        </button>
        <button
          onClick={() => setActiveTab('sample')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'sample'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Sample Row Records
        </button>
      </div>

      {/* Tab Contents */}
      {activeTab === 'schema' ? (
        <DataTable
          columns={schemaColumns}
          data={schema}
          isLoading={isLoading}
          pageSize={10}
          striped
        />
      ) : (
        <DataTable
          columns={sampleDataColumns}
          data={sampleRows}
          isLoading={isLoading}
          pageSize={10}
          striped
        />
      )}
    </motion.div>
  );
};
