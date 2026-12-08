import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Sparkles, UploadCloud, Compass, Play, X, GraduationCap } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { useWorkspace, type ExperienceLevel } from '@/context/WorkspaceContext';

const LEVELS: Array<{ id: ExperienceLevel; label: string; desc: string }> = [
  { id: 'beginner', label: 'Beginner', desc: 'Simple language & step-by-step guidance' },
  { id: 'business', label: 'Business Pro', desc: 'KPI outcomes & decision focus' },
  { id: 'analyst', label: 'Data Analyst', desc: 'Charts, SQL & data quality focus' },
  { id: 'data_scientist', label: 'Data Scientist', desc: 'ML metrics, SHAP & backtesting' },
  { id: 'advanced', label: 'Advanced User', desc: 'Full SQL, MLOps & technical depth' },
];

export const WelcomeModal: React.FC = () => {
  const navigate = useNavigate();
  const {
    isWelcomeOpen,
    completeWelcome,
    setIsSidebarTourOpen,
    experienceLevel,
    setExperienceLevel,
    seedSampleDataset,
  } = useWorkspace();

  return (
    <AnimatePresence>
      {isWelcomeOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm">
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: 12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96 }}
            transition={{ duration: 0.2 }}
            className="w-full max-w-2xl rounded-2xl border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 shadow-2xl overflow-hidden"
          >
            <div className="p-6 bg-gradient-to-r from-blue-600/10 via-violet-600/10 to-indigo-600/10 border-b border-slate-200 dark:border-charcoal-800 flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-violet-600 text-white flex items-center justify-center shadow">
                  <Sparkles className="w-5 h-5" />
                </div>
                <div>
                  <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">
                    Welcome to InsightIQ
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Agentic AI & Predictive Business Intelligence Platform
                  </p>
                </div>
              </div>
              <button
                onClick={completeWelcome}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200"
                aria-label="Skip welcome"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-6 space-y-5">
              <p className="text-xs sm:text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
                <strong>InsightIQ</strong> helps you turn raw data into meaningful insights, predictions, and business decisions.
                Upload your data (CSV, Excel, JSON, Parquet, PDF, DOCX), discover what you can analyze, explore interactive dashboards, and ask AI questions about your information.
              </p>

              {/* Experience Level Picker */}
              <div className="space-y-2">
                <div className="flex items-center gap-1.5 text-xs font-bold text-slate-700 dark:text-slate-200">
                  <GraduationCap className="w-4 h-4 text-blue-500" />
                  <span>Choose Your Experience Level (changeable anytime in Settings):</span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                  {LEVELS.map((lvl) => (
                    <button
                      key={lvl.id}
                      onClick={() => setExperienceLevel(lvl.id)}
                      className={`p-2.5 rounded-xl border text-left transition-all ${
                        experienceLevel === lvl.id
                          ? 'border-blue-500 bg-blue-50/70 dark:bg-blue-950/30 text-blue-700 dark:text-blue-300'
                          : 'border-slate-200 dark:border-charcoal-800 hover:border-slate-300 text-slate-600 dark:text-slate-300'
                      }`}
                    >
                      <p className="text-xs font-bold">{lvl.label}</p>
                      <p className="text-[10px] opacity-75 mt-0.5 leading-tight">{lvl.desc}</p>
                    </button>
                  ))}
                </div>
              </div>

              {/* Primary Onboarding Actions */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
                <Button
                  size="sm"
                  variant="primary"
                  leftIcon={<Compass className="w-4 h-4" />}
                  onClick={async () => {
                    await completeWelcome();
                    setIsSidebarTourOpen(true);
                  }}
                >
                  Start Interactive Tour
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  leftIcon={<UploadCloud className="w-4 h-4" />}
                  onClick={async () => {
                    await completeWelcome();
                    navigate('/data-ingestion');
                  }}
                >
                  Upload My First Dataset
                </Button>
                <Button
                  size="sm"
                  variant="outline"
                  leftIcon={<Play className="w-4 h-4 text-emerald-500" />}
                  onClick={async () => {
                    await completeWelcome();
                    const ds = await seedSampleDataset();
                    if (ds) navigate('/data-discovery');
                  }}
                >
                  Explore Sample Data
                </Button>
              </div>

              <div className="flex justify-end">
                <button onClick={completeWelcome} className="text-2xs text-slate-400 hover:text-slate-600 underline">
                  Skip for now
                </button>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};
