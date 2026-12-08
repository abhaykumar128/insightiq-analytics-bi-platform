import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  FileText,
  Download,
  Calendar,
  Filter,
  CheckCircle2,
  Clock,
  Sparkles,
  FileSpreadsheet,
  FileCode,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import { DataTable } from '@/components/ui/DataTable';
import {
  analyticsService,
  type ReportTemplate,
  type GeneratedReport,
} from '@/services/analyticsService';
import type { TableColumn } from '@/types';

export const ReportCenterPage: React.FC = () => {
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [dateRange, setDateRange] = useState<string>('2018-Q3');
  const [generatingReportId, setGeneratingReportId] = useState<string | null>(null);

  const templates = analyticsService.getReportTemplates();
  const [downloadHistory, setDownloadHistory] = useState<GeneratedReport[]>(
    analyticsService.getDownloadHistory()
  );

  const filteredTemplates = templates.filter(
    (t) => selectedCategory === 'ALL' || t.category === selectedCategory
  );

  const handleExport = (template: ReportTemplate, format: 'CSV' | 'PDF' | 'JSON') => {
    setGeneratingReportId(template.id);

    setTimeout(() => {
      setGeneratingReportId(null);

      // Create downloadable dummy payload
      const filename = `${template.title.replace(/\s+/g, '_')}_${dateRange}.${format.toLowerCase()}`;
      const dummyContent = `Report: ${template.title}\nCategory: ${template.category}\nDate Range: ${dateRange}\nGenerated: ${new Date().toISOString()}\nStatus: Verified\n`;
      const blob = new Blob([dummyContent], { type: 'text/plain;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();

      // Add to download history
      const newReport: GeneratedReport = {
        id: `hist-${Date.now()}`,
        reportName: filename,
        format,
        generatedAt: 'Just now',
        fileSize: format === 'PDF' ? '1.8 MB' : '420 KB',
        recordCount: 99441,
        status: 'Ready',
      };
      setDownloadHistory((prev) => [newReport, ...prev]);
    }, 700);
  };

  const historyColumns: TableColumn<GeneratedReport>[] = [
    {
      key: 'reportName',
      label: 'Generated File Asset',
      sortable: true,
      render: (val, row) => (
        <div className="flex items-center gap-2">
          {row.format === 'PDF' ? (
            <FileText className="w-4 h-4 text-rose-500" />
          ) : (
            <FileSpreadsheet className="w-4 h-4 text-emerald-500" />
          )}
          <span className="font-mono text-xs font-semibold text-slate-900 dark:text-slate-100">{String(val)}</span>
        </div>
      ),
    },
    {
      key: 'format',
      label: 'Format',
      render: (val) => (
        <Badge variant={val === 'PDF' ? 'error' : 'success'} size="sm">
          {String(val)}
        </Badge>
      ),
    },
    { key: 'fileSize', label: 'Size', align: 'right' },
    { key: 'recordCount', label: 'Records Included', align: 'right', render: (val) => Number(val).toLocaleString() },
    { key: 'generatedAt', label: 'Timestamp' },
    {
      key: 'status',
      label: 'Status',
      render: (val) => <Badge variant="success" size="sm" dot>{String(val)}</Badge>,
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
          Executive Report Center & Data Export
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Compile, schedule, export, and distribute business intelligence reports across CSV, PDF, and JSON formats.
        </p>
      </div>

      {/* Filter Controls */}
      <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-44">
            <Select
              options={[
                { value: 'ALL', label: 'All Categories' },
                { value: 'Executive', label: 'Executive Reports' },
                { value: 'Logistics', label: 'Logistics SLA' },
                { value: 'Sales', label: 'Sales & Revenue' },
                { value: 'Quality', label: 'Data Quality' },
              ]}
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
            />
          </div>

          <div className="w-44">
            <Select
              options={[
                { value: '2018-Q3', label: 'Cycle: 2018 Q3' },
                { value: '2018-Q2', label: 'Cycle: 2018 Q2' },
                { value: '2017-Q4', label: 'Cycle: 2017 Q4' },
                { value: 'ALL', label: 'Lifetime (2016-18)' },
              ]}
              value={dateRange}
              onChange={(e) => setDateRange(e.target.value)}
            />
          </div>
        </div>

        <Badge variant="violet" size="md">
          {filteredTemplates.length} Active Report Definitions
        </Badge>
      </div>

      {/* Available Report Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {filteredTemplates.map((template) => {
          const isCurrentGenerating = generatingReportId === template.id;

          return (
            <div
              key={template.id}
              className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col justify-between space-y-4"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Badge variant="default" size="sm">{template.category}</Badge>
                  <span className="text-2xs text-slate-400 font-mono">Cadence: {template.frequency}</span>
                </div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                  {template.title}
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  {template.description}
                </p>
              </div>

              <div className="pt-3 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between">
                <span className="text-2xs text-slate-400">
                  Last: {template.lastGenerated}
                </span>

                <div className="flex items-center gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    leftIcon={<FileSpreadsheet className="w-3.5 h-3.5 text-emerald-500" />}
                    onClick={() => handleExport(template, 'CSV')}
                    isLoading={isCurrentGenerating}
                  >
                    CSV
                  </Button>
                  <Button
                    size="sm"
                    variant="primary"
                    leftIcon={<FileText className="w-3.5 h-3.5" />}
                    onClick={() => handleExport(template, 'PDF')}
                    isLoading={isCurrentGenerating}
                  >
                    PDF
                  </Button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Download History Section */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Recent Export & Download History
          </h3>
          <Badge variant="default" size="sm">Audit Log</Badge>
        </div>

        <DataTable columns={historyColumns} data={downloadHistory} pageSize={5} striped />
      </div>
    </motion.div>
  );
};
