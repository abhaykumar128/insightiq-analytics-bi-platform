import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Database,
  UploadCloud,
  RefreshCw,
  Search,
  ExternalLink,
  CheckCircle2,
  FileSpreadsheet,
} from 'lucide-react';
import { DataTable } from '@/components/ui/DataTable';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { dataManagementService, type ManagedDataset } from '@/services/dataManagementService';
import type { TableColumn } from '@/types';
import { formatNumber } from '@/utils/formatters';

export const DataSourcesPage: React.FC = () => {
  const navigate = useNavigate();
  const [datasets, setDatasets] = useState<ManagedDataset[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  const loadData = async () => {
    setIsLoading(true);
    const result = await dataManagementService.getDatasets();
    setDatasets(result);
    setIsLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const filteredDatasets = datasets.filter(
    (ds) =>
      ds.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ds.filename.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ds.targetTable.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const columns: TableColumn<ManagedDataset>[] = [
    {
      key: 'name',
      label: 'Dataset Name',
      sortable: true,
      render: (val, row) => (
        <div className="flex flex-col">
          <span className="font-semibold text-slate-900 dark:text-slate-100">{String(val)}</span>
          <span className="text-2xs text-slate-400 font-mono">{row.filename}</span>
        </div>
      ),
    },
    {
      key: 'fileType',
      label: 'Type',
      render: (val) => (
        <span className="font-mono text-2xs px-1.5 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-slate-700 dark:text-slate-300 font-semibold">
          {String(val)}
        </span>
      ),
    },
    {
      key: 'fileSize',
      label: 'Size',
      align: 'right',
      render: (val) => <span className="text-slate-600 dark:text-slate-400 font-mono">{String(val)}</span>,
    },
    {
      key: 'rowCount',
      label: 'Row Count',
      sortable: true,
      align: 'right',
      render: (val) => (
        <span className="font-semibold text-slate-800 dark:text-slate-200 font-mono">
          {formatNumber(Number(val))}
        </span>
      ),
    },
    {
      key: 'uploadDate',
      label: 'Upload Date',
      sortable: true,
      render: (val) => <span className="text-slate-500 text-2xs">{String(val)}</span>,
    },
    {
      key: 'status',
      label: 'Status',
      render: (val) => (
        <Badge
          variant={val === 'Staged' || val === 'Ready' ? 'success' : 'info'}
          size="sm"
          dot
        >
          {String(val)}
        </Badge>
      ),
    },
    {
      key: 'targetTable',
      label: 'Staging Target',
      render: (val) => (
        <code className="text-2xs bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 px-1.5 py-0.5 rounded font-mono">
          staging.{String(val)}
        </code>
      ),
    },
    {
      key: 'actions',
      label: 'Actions',
      align: 'right',
      render: (_, row) => (
        <div className="flex items-center justify-end gap-1.5">
          <Button
            size="sm"
            variant="ghost"
            className="text-2xs px-2 py-1 h-7 text-blue-600 dark:text-blue-400"
            onClick={() => navigate(`/dataset-explorer?file=${encodeURIComponent(row.filename)}`)}
          >
            Explore
          </Button>
          {row.id.startsWith('custom-') && (
            <Button
              size="sm"
              variant="ghost"
              className="text-2xs px-2 py-1 h-7 text-rose-500 hover:text-rose-700 hover:bg-rose-50 dark:hover:bg-rose-950/30"
              onClick={() => {
                if (window.confirm(`Delete custom dataset '${row.filename}'?`)) {
                  dataManagementService.deleteDataset(row.id);
                  loadData();
                }
              }}
            >
              Delete
            </Button>
          )}
        </div>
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
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            Data Source Registry
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Registered raw business datasets, schemas, file sizes, and destination staging targets.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="outline"
            leftIcon={<RefreshCw className="w-3.5 h-3.5" />}
            onClick={loadData}
            isLoading={isLoading}
          >
            Refresh
          </Button>
          <Button
            size="sm"
            variant="primary"
            leftIcon={<UploadCloud className="w-3.5 h-3.5" />}
            onClick={() => navigate('/data-ingestion')}
          >
            Ingest New Dataset
          </Button>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Total Datasets</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">{datasets.length} Registered</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Total Ingested Volume</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">1,530,123 Rows</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Storage Footprint</span>
          <p className="text-xl font-bold text-slate-900 dark:text-slate-100 mt-1">115.1 MB Raw</p>
        </div>
        <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
          <span className="text-2xs font-semibold uppercase text-slate-400">Warehouse Pipeline</span>
          <p className="text-xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">100% Staged</p>
        </div>
      </div>

      {/* Search Bar */}
      <div className="max-w-md">
        <Input
          placeholder="Filter datasets by name, filename, or table..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          leftIcon={<Search className="w-4 h-4" />}
          size="sm"
        />
      </div>

      {/* Dataset Table */}
      <DataTable
        columns={columns}
        data={filteredDatasets}
        isLoading={isLoading}
        pageSize={10}
        striped
      />
    </motion.div>
  );
};
