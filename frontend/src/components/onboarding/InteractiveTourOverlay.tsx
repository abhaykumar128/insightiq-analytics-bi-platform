import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronLeft, ChevronRight, X, Compass, CheckCircle2 } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { useWorkspace } from '@/context/WorkspaceContext';

export interface TourStepDef {
  path: string;
  title: string;
  whatItDoes: string;
  whyUseful: string;
  whenToVisit: string;
  dataRequired: string;
  whatToExpect: string;
}

export const SIDEBAR_TOUR_STEPS: TourStepDef[] = [
  {
    path: '/',
    title: 'Overview Dashboard',
    whatItDoes: 'Displays your workspace status, key business metrics, insights, and recommended next actions.',
    whyUseful: 'Gives you an instant starting point and lets returning users resume right where they left off.',
    whenToVisit: 'Whenever you open the platform or switch active datasets.',
    dataRequired: 'None required for welcome view; any uploaded dataset unlocks tailored insights.',
    whatToExpect: 'Adaptive cards, onboarding shortcuts, and live KPI summaries.',
  },
  {
    path: '/workspace/datasets',
    title: 'My Workspace (Datasets & Saved Assets)',
    whatItDoes: 'Permanently stores your uploaded files, saved charts, saved analyses, reports, and AI conversations.',
    whyUseful: 'Ensures your uploaded files and progress never vanish across refreshes or browser restarts.',
    whenToVisit: 'To manage, rename, reprocess, download, archive, or restore your datasets.',
    dataRequired: 'At least one uploaded file or sample workspace.',
    whatToExpect: 'Card & table dataset catalog, search, history, and activity timeline.',
  },
  {
    path: '/data-ingestion',
    title: 'Data Ingestion & Multi-Format Upload',
    whatItDoes: 'Receives CSV, Excel (multi-sheet), JSON, Parquet, PDF, DOCX, and TXT files and stores them durably.',
    whyUseful: 'Detects duplicates via SHA-256 checksums, blocks unsafe macros, and immediately triggers profiling.',
    whenToVisit: 'Whenever you want to bring new business data or documents into InsightIQ.',
    dataRequired: 'Any supported file up to 200 MB.',
    whatToExpect: 'Upload progress, sheet selector, duplicate prompt, and instant data preview.',
  },
  {
    path: '/data-discovery',
    title: 'AI Data Discovery & Analytics Roadmap',
    whatItDoes: 'Explains what your data contains, shows "What Can I Do With This Data?", and builds a step-by-step roadmap.',
    whyUseful: 'Even beginners immediately know which charts, KPIs, and ML models fit their data.',
    whenToVisit: 'Right after uploading a dataset or document.',
    dataRequired: 'Any uploaded dataset or document.',
    whatToExpect: 'Plain-English summary, semantic column roles, use-case readiness, AI chart/ML advice, and roadmap.',
  },
  {
    path: '/data-quality',
    title: 'Data Quality & Validation',
    whatItDoes: 'Audits missing values, duplicate rows, schema anomalies, and quarantined records.',
    whyUseful: 'Prevents bad source records from silently skewing charts or ML forecasts.',
    whenToVisit: 'Before relying on KPIs or training predictive models.',
    dataRequired: 'Profiled tabular dataset.',
    whatToExpect: 'Quality scorecards, rule diagnostics, and downloadable quality audit reports.',
  },
  {
    path: '/etl-pipeline',
    title: 'ETL Pipeline & 3D Data Journey',
    whatItDoes: 'Extracts, cleans, transforms, and loads raw datasets into dimensional warehouse tables.',
    whyUseful: 'Standardizes inconsistent column names, dates, and keys automatically.',
    whenToVisit: 'When preparing raw tables for warehouse reporting.',
    dataRequired: 'Uploaded raw tables.',
    whatToExpect: 'Step-by-step execution progress and animated 2D/3D pipeline flow.',
  },
  {
    path: '/business-analytics',
    title: 'Business Analytics & KPI Explorer',
    whatItDoes: 'Explores Sales, Customers, Products, Geography, Delivery SLAs, and standardized KPI definitions.',
    whyUseful: 'Provides consistent formulas so every stakeholder sees the exact same metric definitions.',
    whenToVisit: 'When analyzing historical performance across time, categories, and regions.',
    dataRequired: 'Structured business records.',
    whatToExpect: 'Interactive charts, global date filtering, and SQL metric glossary.',
  },
  {
    path: '/sales-forecasting',
    title: 'Predictive Analytics & Anomaly Monitor',
    whatItDoes: 'Runs XGBoost, PyTorch LSTM, Isolation Forest, and SHAP explainability on validated time-series.',
    whyUseful: 'Predicts future 7–90 day demand with 90% uncertainty bands and flags abnormal KPI shifts.',
    whenToVisit: 'When you have 30+ days of historical data and want forward projections.',
    dataRequired: 'Chronological timestamp + numeric metric.',
    whatToExpect: 'Historical vs forecast charts, MAE/RMSE model comparison, and SHAP feature attributions.',
  },
  {
    path: '/ai-copilot',
    title: 'AI Business Copilot & AI Intelligence',
    whatItDoes: 'Lets you ask plain-English questions about your active dataset, document, warehouse KPIs, or forecasts.',
    whyUseful: 'Runs validated read-only SQL, searches documents, checks anomalies, and generates charts automatically.',
    whenToVisit: 'Anytime you want fast, evidence-grounded answers or executive reports.',
    dataRequired: 'Active dataset or warehouse connection.',
    whatToExpect: 'Streaming step summaries, verified answers, expandable SQL, charts, and saved history.',
  },
];

export const InteractiveTourOverlay: React.FC = () => {
  const navigate = useNavigate();
  const { isSidebarTourOpen, setIsSidebarTourOpen, completeSidebarTour } = useWorkspace();
  const [stepIdx, setStepIdx] = useState(0);

  const step = SIDEBAR_TOUR_STEPS[stepIdx];

  useEffect(() => {
    if (!isSidebarTourOpen) return;
    const navLink = document.querySelector(`[data-tour-path="${step.path}"]`) as HTMLElement | null;
    if (navLink) {
      navLink.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      navLink.setAttribute('data-tour-active', 'true');
      return () => navLink.removeAttribute('data-tour-active');
    }
  }, [isSidebarTourOpen, step]);

  if (!isSidebarTourOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 pointer-events-none flex items-end sm:items-center justify-center sm:justify-end p-4 sm:pr-8 bg-slate-950/35">
        <motion.div
          key={stepIdx}
          initial={{ opacity: 0, x: 16 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -16 }}
          transition={{ duration: 0.2 }}
          className="pointer-events-auto w-full max-w-md rounded-2xl border border-blue-500/40 bg-white dark:bg-charcoal-900 shadow-2xl p-5 space-y-4"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Compass className="w-4 h-4 text-blue-500" />
              <Badge variant="violet" size="sm">
                Tour Step {stepIdx + 1} of {SIDEBAR_TOUR_STEPS.length}
              </Badge>
            </div>
            <button
              onClick={() => setIsSidebarTourOpen(false)}
              className="p-1 rounded text-slate-400 hover:text-slate-700"
              aria-label="Close tour"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div>
            <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">{step.title}</h3>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-1 leading-relaxed">{step.whatItDoes}</p>
          </div>

          <div className="space-y-2 text-2xs bg-slate-50 dark:bg-charcoal-950 p-3.5 rounded-xl border border-slate-100 dark:border-charcoal-800">
            <p><strong className="text-blue-600 dark:text-blue-400">Why useful:</strong> {step.whyUseful}</p>
            <p><strong className="text-violet-600 dark:text-violet-400">When to visit:</strong> {step.whenToVisit}</p>
            <p><strong className="text-emerald-600 dark:text-emerald-400">Data required:</strong> {step.dataRequired}</p>
            <p><strong className="text-slate-700 dark:text-slate-200">What you'll see:</strong> {step.whatToExpect}</p>
          </div>

          <div className="flex items-center justify-between pt-1">
            <div className="flex items-center gap-2">
              <Button
                size="sm"
                variant="outline"
                disabled={stepIdx === 0}
                leftIcon={<ChevronLeft className="w-3.5 h-3.5" />}
                onClick={() => {
                  const next = Math.max(0, stepIdx - 1);
                  setStepIdx(next);
                  navigate(SIDEBAR_TOUR_STEPS[next].path);
                }}
              >
                Back
              </Button>
              <Button
                size="sm"
                variant="ghost"
                onClick={() => navigate(step.path)}
              >
                Open Tab
              </Button>
            </div>

            {stepIdx < SIDEBAR_TOUR_STEPS.length - 1 ? (
              <Button
                size="sm"
                variant="primary"
                rightIcon={<ChevronRight className="w-3.5 h-3.5" />}
                onClick={() => {
                  const next = stepIdx + 1;
                  setStepIdx(next);
                  navigate(SIDEBAR_TOUR_STEPS[next].path);
                }}
              >
                Next
              </Button>
            ) : (
              <Button
                size="sm"
                variant="primary"
                leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />}
                onClick={completeSidebarTour}
              >
                Finish Tour
              </Button>
            )}
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
};
