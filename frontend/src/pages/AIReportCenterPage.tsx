import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { FileText, Download, Sparkles } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Select } from '@/components/ui/Select';
import { aiService, type GeneratedAIReport } from '@/services/aiService';
import { useWorkspace } from '@/context/WorkspaceContext';

export const AIReportCenterPage: React.FC = () => {
  const {
    reportType,
    setReportType,
    reportCadence: cadence,
    setReportCadence: setCadence,
    aiReports: reports,
    setAiReports: setReports,
    activeAiReport: activeReport,
    setActiveAiReport: setActiveReport,
  } = useWorkspace();
  const [generating, setGenerating] = useState(false);

  const loadReports = async () => {
    const res = await aiService.listReports();
    if (res.success && res.data) {
      setReports(res.data);
      if (res.data.length > 0 && !activeReport) setActiveReport(res.data[0]);
    }
  };

  useEffect(() => {
    if (reports.length === 0) {
      loadReports();
    }
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    const res = await aiService.generateReport(reportType, cadence);
    if (res.success && res.data) {
      setActiveReport(res.data);
      loadReports();
    }
    setGenerating(false);
  };

  const handleExportCSV = (rep: GeneratedAIReport) => {
    const metrics = Object.entries(rep.report_payload.key_business_metrics)
      .map(([k, v]) => `${k},${v}`)
      .join('\n');
    const blob = new Blob([`Report,${rep.title}\nGenerated,${rep.generated_at}\nMetric,Value\n${metrics}`], {
      type: 'text/csv;charset=utf-8;',
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${rep.report_id}.csv`;
    a.click();
  };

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
            AI Report Generation Center
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Compile structured executive, sales, customer, operational, forecasting, and risk reports grounded in warehouse & ML evidence.
          </p>
        </div>
      </div>

      <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
        <Select
          label="Report Domain"
          value={reportType}
          onChange={(e) => setReportType(e.target.value)}
          options={[
            { value: 'executive', label: 'Executive Summary Report' },
            { value: 'sales', label: 'Sales Performance Report' },
            { value: 'customer', label: 'Customer Analytics Report' },
            { value: 'operational', label: 'Operational Logistics Report' },
            { value: 'forecasting', label: 'ML Forecasting Report' },
            { value: 'risk', label: 'Business Risk & Anomaly Report' },
          ]}
        />
        <Select
          label="Cadence"
          value={cadence}
          onChange={(e) => setCadence(e.target.value)}
          options={[
            { value: 'daily', label: 'Daily' },
            { value: 'weekly', label: 'Weekly' },
            { value: 'monthly', label: 'Monthly' },
          ]}
        />
        <Button size="sm" variant="primary" leftIcon={<Sparkles className="w-3.5 h-3.5" />} onClick={handleGenerate} isLoading={generating}>
          Generate AI Report
        </Button>
      </div>

      {activeReport && (
        <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 dark:border-charcoal-800 pb-3">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">{activeReport.title}</h3>
              <p className="text-2xs font-mono text-slate-400">{activeReport.report_id} • {new Date(activeReport.generated_at).toLocaleString()}</p>
            </div>
            <div className="flex items-center gap-2">
              <Button size="sm" variant="outline" leftIcon={<Download className="w-3.5 h-3.5" />} onClick={() => handleExportCSV(activeReport)}>
                Export CSV
              </Button>
              <Button size="sm" variant="outline" leftIcon={<FileText className="w-3.5 h-3.5" />} onClick={() => window.print()}>
                Print / PDF
              </Button>
            </div>
          </div>

          <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">
            {activeReport.report_payload.executive_summary}
          </p>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {Object.entries(activeReport.report_payload.key_business_metrics).map(([k, v]) => (
              <div key={k} className="p-3 rounded-lg border border-slate-100 dark:border-charcoal-800">
                <p className="text-2xs text-slate-400 font-mono truncate">{k}</p>
                <p className="text-sm font-bold text-slate-900 dark:text-slate-100 mt-0.5">{Number(v).toLocaleString()}</p>
              </div>
            ))}
          </div>

          <p className="text-2xs text-slate-400 pt-2 border-t border-slate-100 dark:border-charcoal-800">
            <strong>Sources:</strong> {activeReport.data_sources.join(' • ')} | <strong>Limitations:</strong> {activeReport.limitations}
          </p>
        </div>
      )}

      {reports.length > 1 && (
        <div className="flex flex-wrap gap-2">
          {reports.map((r) => (
            <button
              key={r.report_id}
              onClick={() => setActiveReport(r)}
              className={`px-3 py-1.5 rounded-lg border text-xs ${
                activeReport?.report_id === r.report_id ? 'border-blue-500 text-blue-600' : 'border-slate-200 dark:border-charcoal-800 text-slate-500'
              }`}
            >
              {r.title}
            </button>
          ))}
        </div>
      )}
    </motion.div>
  );
};
