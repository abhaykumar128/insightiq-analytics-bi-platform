import React from 'react';
import { motion } from 'framer-motion';
import { Play } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { useWorkspace } from '@/context/WorkspaceContext';

export const BusinessInvestigationCenterPage: React.FC = () => {
  const {
    investigationQuestion: question,
    setInvestigationQuestion: setQuestion,
    investigationResult: result,
    isInvestigating: loading,
    investigationError: error,
    runInvestigation: handleInvestigate,
  } = useWorkspace();

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              Autonomous Business Investigation Center
            </h2>
            <Badge variant="warning" size="sm" dot>Multi-Step Workflow</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Bounded multi-agent root-factor investigation across SQL KPIs, category contributions, data quality, anomalies, and ML forecasts.
          </p>
        </div>
      </div>

      <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 flex flex-col sm:flex-row gap-3">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          className="flex-1 px-3.5 py-2 rounded-lg border border-slate-200 dark:border-charcoal-700 bg-slate-50 dark:bg-charcoal-950 text-xs"
        />
        <Button size="sm" variant="primary" leftIcon={<Play className="w-3.5 h-3.5" />} onClick={handleInvestigate} isLoading={loading}>
          Run Autonomous Investigation
        </Button>
      </div>

      {error && (
        <div className="p-3 rounded-lg border border-rose-300 bg-rose-50 dark:bg-rose-950/30 text-xs text-rose-700 dark:text-rose-300">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-5">
          <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-3">
            <div className="flex flex-wrap gap-1.5">
              {result.execution_steps.map((s, i) => (
                <Badge key={i} variant="violet" size="sm">✓ {s}</Badge>
              ))}
            </div>
            <p className="text-xs text-slate-800 dark:text-slate-200 leading-relaxed">{result.answer}</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">Evidence-Grounded Findings</h3>
              <ul className="text-xs text-slate-700 dark:text-slate-300 space-y-1.5 list-disc list-inside">
                {result.key_findings.map((f, i) => (
                  <li key={i}>{f}</li>
                ))}
              </ul>
            </div>

            <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 space-y-2.5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">Recommended Actions</h3>
              {result.recommendations.map((rec) => (
                <div key={rec.recommendation_id} className="p-3 rounded-lg border border-slate-100 dark:border-charcoal-800 text-xs space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-900 dark:text-slate-100">{rec.recommended_action}</span>
                    <Badge variant="warning" size="sm">{rec.priority}</Badge>
                  </div>
                  <p className="text-2xs text-slate-400">{rec.uncertainty_limitation}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </motion.div>
  );
};
