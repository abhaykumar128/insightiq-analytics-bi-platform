import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Download,
  Filter,
  FileText,
  AlertCircle,
  Eye,
} from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { DataTable } from '@/components/ui/DataTable';
import { PageHelpButton } from '@/components/onboarding/PageHelpButton';
import {
  dataManagementService,
  type QualityCategoryScore,
  type QualityIssue,
  type RejectedRecord,
} from '@/services/dataManagementService';
import type { TableColumn } from '@/types';

export const DataQualityPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'categories' | 'issues' | 'rejected'>('categories');

  const categories = dataManagementService.getQualityCategories();
  const issues = dataManagementService.getQualityIssues();
  const rejected = dataManagementService.getRejectedRecords();

  const handleDownloadReport = () => {
    const reportData = {
      compositeScore: '99.6%',
      evaluatedAt: new Date().toISOString(),
      categories,
      issues,
      rejectedRecordsCount: rejected.length,
    };
    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `data_quality_report_${Date.now()}.json`;
    a.click();
  };

  const issueColumns: TableColumn<QualityIssue>[] = [
    {
      key: 'severity',
      label: 'Severity',
      render: (val) => (
        <Badge
          variant={val === 'CRITICAL' ? 'error' : val === 'WARNING' ? 'warning' : 'info'}
          size="sm"
        >
          {String(val)}
        </Badge>
      ),
    },
    {
      key: 'ruleName',
      label: 'Validation Rule',
      sortable: true,
      render: (val) => <span className="font-mono text-xs font-semibold">{String(val)}</span>,
    },
    {
      key: 'table',
      label: 'Target Table',
      render: (val) => <code className="text-2xs font-mono text-blue-500">{String(val)}</code>,
    },
    { key: 'column', label: 'Field' },
    { key: 'description', label: 'Rule Diagnostic' },
    {
      key: 'affectedCount',
      label: 'Affected Records',
      align: 'right',
      render: (val) => <span className="font-mono text-xs font-semibold">{Number(val).toLocaleString()}</span>,
    },
  ];

  const rejectedColumns: TableColumn<RejectedRecord>[] = [
    { key: 'id', label: 'Quarantine ID', render: (val) => <span className="font-mono text-2xs">{String(val)}</span> },
    { key: 'dataset', label: 'Source File', render: (val) => <span className="font-mono text-2xs text-slate-400">{String(val)}</span> },
    { key: 'rowNumber', label: 'Line #', align: 'right' },
    { key: 'reason', label: 'Rejection Cause', render: (val) => <span className="text-xs text-rose-500 font-medium">{String(val)}</span> },
    {
      key: 'rawPayload',
      label: 'Captured Row Payload',
      render: (val) => (
        <pre className="text-2xs font-mono bg-slate-100 dark:bg-charcoal-800 p-1 rounded max-w-xs truncate">
          {JSON.stringify(val)}
        </pre>
      ),
    },
    { key: 'quarantinedAt', label: 'Quarantined At', render: (val) => <span className="text-2xs text-slate-400">{String(val)}</span> },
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
            Data Quality & Governance Hub
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            5-pillar statistical data validation with weighted composite scoring and rejected-record quarantine.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <PageHelpButton pageId="data-quality" />
          <Button
            size="sm"
            variant="outline"
            leftIcon={<Download className="w-3.5 h-3.5" />}
            onClick={handleDownloadReport}
          >
            Download Quality Report
          </Button>
        </div>
      </div>

      {/* Composite Quality Score Hero Card */}
      <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold text-2xl shadow-sm shrink-0">
            A+
          </div>
          <div>
            <span className="text-2xs font-semibold uppercase tracking-wider text-slate-400">
              Composite Quality Index
            </span>
            <div className="flex items-baseline gap-2 mt-0.5">
              <span className="text-3xl font-extrabold text-slate-900 dark:text-slate-50">
                99.6%
              </span>
              <Badge variant="success" size="sm" dot>
                Governance Compliant
              </Badge>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
              50 validation rules evaluated across 1.53M records with zero critical referential violations.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-6 border-t md:border-t-0 md:border-l border-slate-100 dark:border-charcoal-800 pt-4 md:pt-0 md:pl-6 w-full md:w-auto">
          <div>
            <span className="text-2xs font-semibold text-slate-400 uppercase">Rules Passed</span>
            <p className="text-lg font-bold text-emerald-600 mt-0.5">49 / 50</p>
          </div>
          <div>
            <span className="text-2xs font-semibold text-slate-400 uppercase">Warnings</span>
            <p className="text-lg font-bold text-amber-500 mt-0.5">1</p>
          </div>
          <div>
            <span className="text-2xs font-semibold text-slate-400 uppercase">Quarantined</span>
            <p className="text-lg font-bold text-rose-500 mt-0.5">{rejected.length}</p>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-200 dark:border-charcoal-800 gap-4">
        <button
          onClick={() => setActiveTab('categories')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'categories'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Quality Pillars (5 Categories)
        </button>
        <button
          onClick={() => setActiveTab('issues')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'issues'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Issue Diagnostics ({issues.length})
        </button>
        <button
          onClick={() => setActiveTab('rejected')}
          className={`pb-2.5 text-xs font-semibold border-b-2 transition-colors ${
            activeTab === 'rejected'
              ? 'border-blue-600 text-blue-600 dark:border-blue-400 dark:text-blue-400'
              : 'border-transparent text-slate-500 hover:text-slate-800 dark:hover:text-slate-200'
          }`}
        >
          Quarantined Records ({rejected.length})
        </button>
      </div>

      {/* Tab Panels */}
      {activeTab === 'categories' && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {categories.map((cat, i) => (
            <div
              key={i}
              className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-3"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-900 dark:text-slate-100 uppercase tracking-wider">
                  {cat.category}
                </span>
                <Badge variant={cat.status === 'Pass' ? 'success' : 'warning'} size="sm">
                  {cat.status}
                </Badge>
              </div>

              <div className="flex items-baseline gap-2">
                <span className="text-2xl font-bold text-slate-900 dark:text-slate-100">
                  {cat.score.toFixed(1)}%
                </span>
                <span className="text-2xs text-slate-400 font-mono">
                  (Weight: {(cat.weight * 100).toFixed(0)}%)
                </span>
              </div>

              <p className="text-2xs text-slate-500 dark:text-slate-400 leading-relaxed">
                {cat.description}
              </p>

              <div className="pt-2 border-t border-slate-100 dark:border-charcoal-800 flex justify-between text-2xs text-slate-400 font-mono">
                <span>Tested: {cat.rulesTested} rules</span>
                <span className="text-emerald-500 font-semibold">{cat.passedCount} passed</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {activeTab === 'issues' && (
        <DataTable columns={issueColumns} data={issues} pageSize={5} striped />
      )}

      {activeTab === 'rejected' && (
        <DataTable columns={rejectedColumns} data={rejected} pageSize={5} striped />
      )}
    </motion.div>
  );
};
