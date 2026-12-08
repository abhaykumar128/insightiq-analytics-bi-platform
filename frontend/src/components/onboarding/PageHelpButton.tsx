import React, { useState } from 'react';
import { HelpCircle, BookOpen, CheckCircle2, X, Search } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { useWorkspace } from '@/context/WorkspaceContext';

const PAGE_GUIDES: Record<string, { title: string; steps: Array<{ heading: string; text: string }> }> = {
  'data-quality': {
    title: 'How to Use Data Quality',
    steps: [
      { heading: '1. Quality Score', text: 'Summarizes overall completeness and uniqueness. Scores below 95% indicate missing values or duplicates needing review.' },
      { heading: '2. Missing Value Analysis', text: 'Shows which columns contain empty cells that could bias sums or ML models.' },
      { heading: '3. Duplicate & Invalid Records', text: 'Quarantines malformed rows safely so raw source files remain untouched.' },
      { heading: '4. Next Step', text: 'Once quality is verified, explore charts or return to your Analytics Roadmap.' },
    ],
  },
  'sales-forecasting': {
    title: 'How to Use Predictive Forecasting',
    steps: [
      { heading: '1. Historical vs Forecast', text: 'Solid lines show verified past actuals; dashed lines show future ML predictions.' },
      { heading: '2. Target & Horizon', text: 'Switch between Revenue and Order Volume across 7, 14, 30, or 90-day horizons.' },
      { heading: '3. Model Selection', text: 'Compare Seasonal Baseline, Tuned XGBoost, and PyTorch LSTM using chronological MAE/RMSE.' },
      { heading: '4. Prediction Uncertainty', text: 'The shaded band is a 90% empirical error interval—treat forecasts as guidance, not guarantees.' },
    ],
  },
  'ai-copilot': {
    title: 'How to Use AI Business Copilot',
    steps: [
      { heading: '1. Active Dataset Context', text: 'Check the header selector—Copilot answers questions grounded in whichever dataset or document is active.' },
      { heading: '2. Suggested Questions', text: 'Click any suggested prompt or type your own business question in plain English.' },
      { heading: '3. Evidence & SQL Transparency', text: 'Expand "View SQL" and inspect cited tables or document pages behind every metric.' },
      { heading: '4. Persistent Sessions', text: 'Conversations are saved automatically so you can switch tabs or refresh and resume anytime.' },
    ],
  },
  'data-discovery': {
    title: 'How to Use AI Data Discovery',
    steps: [
      { heading: '1. Plain-English Summary', text: 'Reads your dataset deterministically to explain what rows represent, time span, and quality.' },
      { heading: '2. What Can I Do With This Data?', text: 'Shows ready-to-use analyses vs capabilities blocked by missing columns or short history.' },
      { heading: '3. Personalized Roadmap', text: 'Follow step-by-step guided tasks customized specifically to your upload.' },
      { heading: '4. Charts & ML Advisor', text: 'Preview AI-recommended charts and save them directly to My Workspace.' },
    ],
  },
  'data-ingestion': {
    title: 'How to Upload Datasets & Documents',
    steps: [
      { heading: '1. Supported Formats', text: 'Upload CSV, Excel (XLSX/XLS), JSON, Parquet, PDF, DOCX, or TXT files up to 200 MB.' },
      { heading: '2. Duplicate Protection', text: 'SHA-256 checksums detect identical files so you can open existing data, copy, or version it.' },
      { heading: '3. Permanent Storage', text: 'Files are saved on the backend and appear permanently in My Workspace -> My Datasets.' },
    ],
  },
};

const GLOSSARY_TERMS = [
  { term: 'ETL (Extract, Transform, Load)', simple: 'Automatically cleans, standardizes, and structures raw files so charts and KPIs calculate accurately.', tech: 'Python/Pandas chunked extraction, schema validation, deduplication, and SQL dimensional loading.' },
  { term: 'EDA (Exploratory Data Analysis)', simple: 'Inspecting averages, distributions, correlations, and outliers before drawing conclusions.', tech: 'Deterministic quantiles, Pearson correlations, IQR outlier counts, and cardinality checks.' },
  { term: 'KPI (Key Performance Indicator)', simple: 'A standardized business measurement (like Total Revenue or Late Delivery Rate) shared across all teams.', tech: 'SQL-governed metric definitions in analytics.* views with explicit grain and null rules.' },
  { term: 'RAG (Retrieval-Augmented Generation)', simple: 'Lets the AI read your uploaded documents and system guides before answering so it cites real evidence.', tech: 'FAISS vector index with 384-dim embeddings, chunk metadata, and lexical reranking.' },
  { term: 'Anomaly Detection', simple: 'Automatically spots unusual spikes or drops in metrics so teams investigate issues early.', tech: 'Causal 28-day rolling Z-score + Isolation Forest + optional PyTorch Autoencoder.' },
  { term: 'Forecasting & Prediction Intervals', simple: 'Uses past patterns to estimate future demand along with a shaded expected error range.', tech: 'Chronological splits (no shuffling) evaluated via MAE, RMSE, and WAPE with empirical residual quantiles.' },
];

export const PageHelpButton: React.FC<{ pageId: string }> = ({ pageId }) => {
  const { activePageTourId, setActivePageTourId, markPageTourCompleted, experienceLevel } = useWorkspace();
  const guide = PAGE_GUIDES[pageId] || PAGE_GUIDES['data-discovery'];
  const isOpen = activePageTourId === pageId;

  return (
    <>
      <Button
        size="sm"
        variant="outline"
        leftIcon={<HelpCircle className="w-3.5 h-3.5 text-blue-500" />}
        onClick={() => setActivePageTourId(pageId)}
      >
        How to Use This Page
      </Button>

      <AnimatePresence>
        {isOpen && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/60 backdrop-blur-sm">
            <motion.div
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              className="w-full max-w-lg rounded-2xl border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 shadow-2xl p-6 space-y-4"
            >
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-charcoal-800 pb-3">
                <div className="flex items-center gap-2">
                  <HelpCircle className="w-4 h-4 text-blue-500" />
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{guide.title}</h3>
                  <Badge variant="default" size="sm">{experienceLevel}</Badge>
                </div>
                <button onClick={() => setActivePageTourId(null)} className="text-slate-400 hover:text-slate-700">
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="space-y-3">
                {guide.steps.map((s) => (
                  <div key={s.heading} className="p-3 rounded-xl bg-slate-50 dark:bg-charcoal-950 border border-slate-100 dark:border-charcoal-800">
                    <p className="text-xs font-bold text-slate-900 dark:text-slate-100">{s.heading}</p>
                    <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5">{s.text}</p>
                  </div>
                ))}
              </div>
              <div className="flex justify-end">
                <Button size="sm" variant="primary" leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />} onClick={() => markPageTourCompleted(pageId)}>
                  Got It
                </Button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
};

export const GlossaryModal: React.FC = () => {
  const { isGlossaryOpen, setIsGlossaryOpen, experienceLevel } = useWorkspace();
  const [query, setQuery] = useState('');

  if (!isGlossaryOpen) return null;
  const filtered = GLOSSARY_TERMS.filter(
    (g) => g.term.toLowerCase().includes(query.toLowerCase()) || g.simple.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/60 backdrop-blur-sm">
      <div className="w-full max-w-2xl rounded-2xl border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 shadow-2xl p-6 space-y-4 max-h-[85vh] overflow-y-auto">
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-charcoal-800 pb-3">
          <div className="flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-violet-500" />
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Platform Help & Analytics Glossary
            </h3>
          </div>
          <button onClick={() => setIsGlossaryOpen(false)} className="text-slate-400 hover:text-slate-700">
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search terms (ETL, RAG, KPI, Forecasting, Anomaly)..."
            className="w-full pl-9 pr-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-charcoal-700 bg-slate-50 dark:bg-charcoal-950"
          />
        </div>

        <div className="space-y-3">
          {filtered.map((item) => (
            <div key={item.term} className="p-3.5 rounded-xl border border-slate-200 dark:border-charcoal-800 space-y-1.5">
              <p className="text-xs font-bold text-slate-900 dark:text-slate-100">{item.term}</p>
              <p className="text-xs text-slate-600 dark:text-slate-300">{item.simple}</p>
              <details open={experienceLevel === 'advanced' || experienceLevel === 'data_scientist'}>
                <summary className="text-2xs text-blue-500 cursor-pointer">Technical Details</summary>
                <p className="text-2xs text-slate-400 mt-1 font-mono">{item.tech}</p>
              </details>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
