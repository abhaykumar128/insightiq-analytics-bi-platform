import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, CheckCircle2, Clock, AlertCircle, ExternalLink } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { useWorkspace } from '@/context/WorkspaceContext';

interface JourneyStage {
  id: string;
  label: string;
  path: string;
  beginnerDesc: string;
  status: 'Completed' | 'Processing' | 'Not started' | 'Warning';
  input: string;
  output: string;
}

export const AnimatedDataJourney: React.FC = () => {
  const navigate = useNavigate();
  const { activeUploadedDataset, activeDiscovery } = useWorkspace();
  const [selectedId, setSelectedId] = useState<string>('upload');

  const hasDs = Boolean(activeUploadedDataset);
  const discReady = activeUploadedDataset?.ai_analysis_status === 'completed';
  const qualityWarn = (activeUploadedDataset?.data_quality_score ?? 100) < 90;
  const fcReady = Boolean(activeDiscovery?.discovery?.capabilities?.supports_forecasting);

  const stages: JourneyStage[] = [
    {
      id: 'upload',
      label: '1. Upload',
      path: '/data-ingestion',
      beginnerDesc: 'Bring your CSV, Excel, JSON, Parquet, PDF, DOCX, or TXT file safely into persistent storage.',
      status: hasDs ? 'Completed' : 'Not started',
      input: 'Raw local file',
      output: hasDs ? `${activeUploadedDataset?.original_filename}` : 'Pending upload',
    },
    {
      id: 'discovery',
      label: '2. AI Understanding',
      path: '/data-discovery',
      beginnerDesc: 'AI identifies your domain, explains what rows mean, and discovers what analyses fit your data.',
      status: discReady ? 'Completed' : hasDs ? 'Processing' : 'Not started',
      input: 'Parsed dataset/document',
      output: discReady ? `Domain: ${activeUploadedDataset?.detected_domain}` : 'Waiting',
    },
    {
      id: 'profiling',
      label: '3. Data Profiling',
      path: '/data-profiling',
      beginnerDesc: 'Computes exact row counts, missing %, min/max ranges, unique counts, and candidate keys.',
      status: discReady ? 'Completed' : 'Not started',
      input: 'Raw columns',
      output: hasDs ? `${activeUploadedDataset?.row_count.toLocaleString()} rows profiled` : 'Waiting',
    },
    {
      id: 'quality',
      label: '4. Quality Check',
      path: '/data-quality',
      beginnerDesc: 'Flags missing values, duplicates, and malformed rows so bad data never corrupts insights.',
      status: !hasDs ? 'Not started' : qualityWarn ? 'Warning' : 'Completed',
      input: 'Column statistics',
      output: hasDs ? `Score: ${activeUploadedDataset?.data_quality_score ?? '—'}%` : 'Waiting',
    },
    {
      id: 'etl',
      label: '5. ETL Processing',
      path: '/etl-pipeline',
      beginnerDesc: 'Cleans whitespace, standardizes dates, and transforms data into structured tables.',
      status: hasDs ? 'Completed' : 'Not started',
      input: 'Validated rows',
      output: 'Clean analytical schema',
    },
    {
      id: 'warehouse',
      label: '6. Data Warehouse',
      path: '/data-warehouse',
      beginnerDesc: 'Organizes facts and dimensions safely to prevent double-counting in reports.',
      status: 'Completed',
      input: 'Cleaned tables',
      output: 'PostgreSQL / Workspace Store',
    },
    {
      id: 'eda',
      label: '7. Exploratory Analysis',
      path: '/dataset-explorer',
      beginnerDesc: 'Inspect raw tables, recommended charts, distributions, and correlations visually.',
      status: hasDs ? 'Completed' : 'Not started',
      input: 'Structured rows',
      output: `${activeDiscovery?.discovery?.chart_recommendations?.length || 0} chart suggestions`,
    },
    {
      id: 'bi',
      label: '8. Business Intelligence',
      path: '/business-analytics',
      beginnerDesc: 'View standardized KPIs across sales, categories, regions, and operational SLAs.',
      status: 'Completed',
      input: 'Warehouse views',
      output: 'Interactive KPIs & Power BI views',
    },
    {
      id: 'ml',
      label: '9. Machine Learning',
      path: '/sales-forecasting',
      beginnerDesc: 'Trains forecasting and anomaly detection models when sufficient numeric/date history exists.',
      status: fcReady || !hasDs ? 'Completed' : 'Warning',
      input: 'Chronological features',
      output: fcReady || !hasDs ? 'Forecasts & Anomalies ready' : 'Needs 30+ dates for forecasting',
    },
    {
      id: 'genai',
      label: '10. Generative AI Copilot',
      path: '/ai-copilot',
      beginnerDesc: 'Ask plain-English questions; Copilot runs SQL, searches PDFs, and cites verified evidence.',
      status: 'Completed',
      input: 'Active dataset + RAG + ML',
      output: 'Grounded Q&A & charts',
    },
    {
      id: 'decisions',
      label: '11. Business Decisions',
      path: '/ai-reports',
      beginnerDesc: 'Export executive reports and review prioritized, uncertainty-aware recommendations.',
      status: 'Completed',
      input: 'Verified findings',
      output: 'Saved Reports & Roadmap progress',
    },
  ];

  const activeStage = stages.find((s) => s.id === selectedId) || stages[0];

  return (
    <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
            Interactive Data Lifecycle Journey
          </h3>
          <p className="text-2xs text-slate-500">
            Click any stage to see how raw files become trusted business decisions. Statuses reflect your actual workspace state.
          </p>
        </div>
        <Button size="sm" variant="ghost" onClick={() => navigate('/pipeline-3d')}>
          Open 3D Pipeline
        </Button>
      </div>

      {/* Responsive Stage Pills */}
      <div className="flex flex-wrap items-center gap-1.5">
        {stages.map((st, idx) => {
          const isSelected = st.id === selectedId;
          return (
            <React.Fragment key={st.id}>
              <motion.button
                whileHover={{ y: -1 }}
                onClick={() => setSelectedId(st.id)}
                className={`px-2.5 py-1.5 rounded-lg border text-2xs font-semibold flex items-center gap-1.5 transition-colors ${
                  isSelected
                    ? 'border-blue-500 bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300'
                    : 'border-slate-200 dark:border-charcoal-800 text-slate-600 dark:text-slate-300 hover:border-slate-300'
                }`}
              >
                {st.status === 'Completed' && <CheckCircle2 className="w-3 h-3 text-emerald-500" />}
                {st.status === 'Processing' && <Clock className="w-3 h-3 text-blue-500 animate-spin" />}
                {st.status === 'Warning' && <AlertCircle className="w-3 h-3 text-amber-500" />}
                <span>{st.label}</span>
              </motion.button>
              {idx < stages.length - 1 && <ArrowRight className="w-3 h-3 text-slate-300 dark:text-charcoal-700 hidden sm:inline" />}
            </React.Fragment>
          );
        })}
      </div>

      {/* Selected Stage Inspector */}
      <div className="p-4 rounded-xl bg-slate-50 dark:bg-charcoal-950 border border-slate-100 dark:border-charcoal-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold text-slate-900 dark:text-slate-100">{activeStage.label}</span>
            <Badge
              variant={activeStage.status === 'Completed' ? 'success' : activeStage.status === 'Warning' ? 'warning' : 'default'}
              size="sm"
            >
              {activeStage.status}
            </Badge>
          </div>
          <p className="text-xs text-slate-600 dark:text-slate-300">{activeStage.beginnerDesc}</p>
          <p className="text-2xs text-slate-400 font-mono">
            Input: {activeStage.input} → Output: {activeStage.output}
          </p>
        </div>
        <Button
          size="sm"
          variant="outline"
          rightIcon={<ExternalLink className="w-3.5 h-3.5" />}
          onClick={() => navigate(activeStage.path)}
        >
          Open Stage
        </Button>
      </div>
    </div>
  );
};
