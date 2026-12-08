import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Server,
  Layers,
  Database,
  Eye,
  Key,
  GitFork,
  Code,
  FileCode,
} from 'lucide-react';
import { DataTable } from '@/components/ui/DataTable';
import { Badge } from '@/components/ui/Badge';
import {
  dataManagementService,
  type WarehouseTable,
  type WarehouseView,
} from '@/services/dataManagementService';
import type { TableColumn } from '@/types';
import { formatNumber } from '@/utils/formatters';

export const DataWarehousePage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'tables' | 'views'>('tables');

  const tables = dataManagementService.getWarehouseTables();
  const views = dataManagementService.getWarehouseViews();

  const tableColumns: TableColumn<WarehouseTable>[] = [
    {
      key: 'name',
      label: 'Table Identifier',
      sortable: true,
      render: (val, row) => (
        <div className="flex flex-col">
          <span className="font-mono text-xs font-bold text-slate-900 dark:text-slate-100">
            {row.schema}.{String(val)}
          </span>
          <span className="text-2xs text-slate-400 mt-0.5">{row.description}</span>
        </div>
      ),
    },
    {
      key: 'type',
      label: 'Classification',
      render: (val) => (
        <Badge variant={val === 'FACT' ? 'violet' : 'info'} size="sm">
          {String(val)}
        </Badge>
      ),
    },
    {
      key: 'grain',
      label: 'Table Grain',
      render: (val) => <span className="text-2xs text-slate-600 dark:text-slate-300 italic">{String(val)}</span>,
    },
    {
      key: 'rowCount',
      label: 'Row Count',
      align: 'right',
      sortable: true,
      render: (val) => (
        <span className="font-mono text-xs font-semibold text-slate-800 dark:text-slate-200">
          {formatNumber(Number(val))}
        </span>
      ),
    },
    {
      key: 'primaryKey',
      label: 'Primary / Surrogate Key',
      render: (val) => (
        <div className="flex items-center gap-1 text-2xs font-mono text-amber-600 dark:text-amber-400">
          <Key className="w-3 h-3 shrink-0" />
          <span>{String(val)}</span>
        </div>
      ),
    },
    {
      key: 'foreignKeys',
      label: 'Dimension Foreign Keys',
      render: (val) => {
        const arr = Array.isArray(val) ? val : [];
        if (arr.length === 0) return <span className="text-2xs text-slate-400">—</span>;
        return (
          <div className="flex gap-1 flex-wrap">
            {arr.map((k, i) => (
              <span key={i} className="text-2xs font-mono px-1 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-slate-600 dark:text-slate-300">
                {String(k)}
              </span>
            ))}
          </div>
        );
      },
    },
    {
      key: 'scdType',
      label: 'SCD Strategy',
      render: (val) => (
        <span className="text-2xs text-slate-500 font-mono">
          {val ? String(val) : 'Transaction Fact'}
        </span>
      ),
    },
  ];

  const viewColumns: TableColumn<WarehouseView>[] = [
    {
      key: 'name',
      label: 'Analytics View',
      sortable: true,
      render: (val) => (
        <code className="text-xs font-bold font-mono text-blue-600 dark:text-blue-400">
          analytics.{String(val)}
        </code>
      ),
    },
    { key: 'description', label: 'Business Purpose' },
    { key: 'grain', label: 'View Grain' },
    {
      key: 'baseTables',
      label: 'Underlying Warehouse Tables',
      render: (val) => {
        const arr = Array.isArray(val) ? val : [];
        return (
          <div className="flex gap-1 flex-wrap">
            {arr.map((t, i) => (
              <span key={i} className="text-2xs font-mono px-1.5 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-slate-700 dark:text-slate-300">
                {String(t)}
              </span>
            ))}
          </div>
        );
      },
    },
    {
      key: 'definitionSnippet',
      label: 'SQL Logic Snippet',
      render: (val) => (
        <pre className="text-2xs font-mono bg-slate-900 text-slate-200 p-1.5 rounded max-w-sm truncate">
          {String(val)}
        </pre>
      ),
    },
  ];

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
            PostgreSQL Data Warehouse Explorer
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Explore Kimball star-schema relational architecture: 4 facts, 6 dimensions, surrogate keys, and analytical views.
          </p>
        </div>
        <Badge variant="violet" size="md">
          Schema: warehouse & analytics
        </Badge>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Fact Tables</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">4 Tables</p>
          <span className="text-2xs text-slate-500">Orders, Items, Payments, Reviews</span>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Dimension Tables</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">6 Dimensions</p>
          <span className="text-2xs text-slate-500">Customer, Product, Seller, Date, Geo, Payment</span>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Double-Counting Prevention</span>
          <p className="text-xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">Enforced</p>
          <span className="text-2xs text-slate-500">Separated header vs item-grain facts</span>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Reporting Views</span>
          <p className="text-xl font-bold text-blue-600 dark:text-blue-400 mt-1">{views.length} Views</p>
          <span className="text-2xs text-slate-500">Materialized daily/monthly aggregates</span>
        </div>
      </div>

      {/* Tab Switcher */}
      <div className="flex border-b border-slate-200 dark:border-charcoal-800 gap-4">
        <button
          onClick={() => setActiveTab('tables')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'tables'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Facts & Dimensions Catalog ({tables.length})
        </button>
        <button
          onClick={() => setActiveTab('views')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'views'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Analytical Reporting Views ({views.length})
        </button>
      </div>

      {/* Tab Tables */}
      {activeTab === 'tables' ? (
        <DataTable columns={tableColumns} data={tables} pageSize={10} striped />
      ) : (
        <DataTable columns={viewColumns} data={views} pageSize={10} striped />
      )}
    </motion.div>
  );
};
