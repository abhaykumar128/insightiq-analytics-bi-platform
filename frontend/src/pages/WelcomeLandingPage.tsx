import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Sparkles,
  UploadCloud,
  Compass,
  CheckCircle2,
  Users,
  Briefcase,
  GraduationCap,
  BarChart3,
  Cpu,
  HelpCircle,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { AnimatedDataJourney } from '@/components/onboarding/AnimatedDataJourney';
import { useWorkspace } from '@/context/WorkspaceContext';

export const WelcomeLandingPage: React.FC = () => {
  const navigate = useNavigate();
  const { setIsSidebarTourOpen, seedSampleDataset } = useWorkspace();

  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="space-y-8 pb-10">
      {/* Hero Section */}
      <div className="p-8 rounded-2xl border border-blue-500/20 bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 text-white shadow-xl space-y-4">
        <Badge variant="violet" size="sm" dot>InsightIQ Platform Guide</Badge>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight max-w-3xl">
          Turn Any Supported Data Into Intelligent Business Insights.
        </h1>
        <p className="text-xs sm:text-sm text-slate-300 max-w-2xl leading-relaxed">
          Upload your data, discover what it contains, explore meaningful patterns, generate machine learning predictions, and ask AI questions — all in one guided analytics workspace.
        </p>
        <div className="flex flex-wrap gap-3 pt-2">
          <Button size="sm" variant="primary" leftIcon={<UploadCloud className="w-4 h-4" />} onClick={() => navigate('/data-ingestion')}>
            Start Exploring Data
          </Button>
          <Button size="sm" variant="outline" leftIcon={<Compass className="w-4 h-4" />} onClick={() => setIsSidebarTourOpen(true)}>
            See How It Works (Interactive Tour)
          </Button>
          <Button
            size="sm"
            variant="ghost"
            onClick={async () => {
              const ds = await seedSampleDataset();
              if (ds) navigate('/data-discovery');
            }}
          >
            Try Sample Workspace
          </Button>
        </div>
      </div>

      {/* Problem vs Solution */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="p-6 rounded-xl border border-rose-200 dark:border-rose-900/40 bg-white dark:bg-charcoal-900 space-y-2.5">
          <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">Why Traditional Tools Fall Short</h2>
          <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1.5 list-disc list-inside">
            <li>Teams collect CSVs, Excel sheets, and PDFs without knowing what analyses they support.</li>
            <li>Manual cleaning, formatting, and schema mapping consumes hours before any chart appears.</li>
            <li>Traditional BI tools require SQL knowledge and separate tools for ML & AI Q&A.</li>
            <li>Important drops or anomalies go unnoticed until stakeholders ask weeks later.</li>
          </ul>
        </div>
        <div className="p-6 rounded-xl border border-emerald-200 dark:border-emerald-900/40 bg-white dark:bg-charcoal-900 space-y-2.5">
          <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">How InsightIQ Solves This</h2>
          <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1.5 list-disc list-inside">
            <li>Automatic AI Data Discovery profiles columns and explains what your data means in plain English.</li>
            <li>Rule-verified "What Can I Do With This Data?" cards plus a personalized step-by-step roadmap.</li>
            <li>Unified persistent workspaces: upload once and resume chats, charts, and reports anytime.</li>
            <li>Evidence-grounded AI Copilot + validated ML forecasting & anomaly detection in one place.</li>
          </ul>
        </div>
      </div>

      {/* Animated Data Lifecycle */}
      <AnimatedDataJourney />

      {/* Who Can Use It? */}
      <div className="space-y-3">
        <h2 className="text-base font-bold text-slate-900 dark:text-slate-100">Who Uses InsightIQ & Why</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { icon: Briefcase, title: 'Business Owners & Executives', desc: 'Track revenue, spot category winners, and export executive briefings without writing SQL.' },
            { icon: BarChart3, title: 'Data & Operations Analysts', desc: 'Audit data quality, inspect ETL workflows, run read-only SQL, and explore regional SLAs.' },
            { icon: Cpu, title: 'Data Scientists', desc: 'Compare Baseline, XGBoost, and PyTorch LSTM with chronological MAE/RMSE/WAPE & SHAP.' },
            { icon: GraduationCap, title: 'Students & Non-Technical Teams', desc: 'Follow beginner-friendly tours, glossaries, and AI-recommended charts on any CSV or PDF.' },
          ].map((aud) => {
            const Icon = aud.icon;
            return (
              <div key={aud.title} className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-2">
                <Icon className="w-5 h-5 text-blue-500" />
                <h3 className="text-xs font-bold text-slate-900 dark:text-slate-100">{aud.title}</h3>
                <p className="text-2xs text-slate-500 leading-relaxed">{aud.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* FAQ */}
      <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-3">
        <div className="flex items-center gap-2">
          <HelpCircle className="w-4 h-4 text-violet-500" />
          <h2 className="text-sm font-bold text-slate-900 dark:text-slate-100">Frequently Asked Questions</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          {[
            ['Which file formats are supported?', 'CSV, XLSX, XLS (multi-sheet), JSON, JSONL, Parquet, PDF, DOCX, and TXT up to 200 MB.'],
            ['Do I need coding or SQL knowledge?', 'No. Guided Discovery, Recommended Charts, and AI Copilot handle everything visually.'],
            ['Can I close the browser and return later?', 'Yes. Files and workspace metadata persist durably on the backend and auto-restore on reload.'],
            ['Can I ask questions about PDFs?', 'Yes. PDFs are parsed with page references so Copilot cites exact page excerpts and risks.'],
            ['When is Machine Learning enabled?', 'Forecasting requires 30+ chronological dates; Anomaly Detection runs on numeric KPIs with 20+ rows.'],
            ['What are the AI limitations?', 'AI never fabricates missing data, never invents profit margins without cost columns, and notes observational limits.'],
          ].map(([q, a]) => (
            <div key={q} className="p-3 rounded-lg bg-slate-50 dark:bg-charcoal-950 border border-slate-100 dark:border-charcoal-800">
              <p className="font-bold text-slate-900 dark:text-slate-100">{q}</p>
              <p className="text-2xs text-slate-500 mt-1">{a}</p>
            </div>
          ))}
        </div>
      </div>
    </motion.div>
  );
};
