import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Lightbulb, RefreshCw, CheckCircle, XCircle } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { aiService } from '@/services/aiService';
import { useWorkspace } from '@/context/WorkspaceContext';

export const AIInsightCenterPage: React.FC = () => {
  const { insights, setInsights } = useWorkspace();
  const [loading, setLoading] = useState(insights.length === 0);

  const load = async (refresh = false) => {
    setLoading(true);
    const res = await aiService.listInsights(refresh);
    if (res.success && res.data) {
      setInsights(res.data);
    }
    setLoading(false);
  };

  useEffect(() => {
    if (insights.length === 0) {
      load(false);
    }
  }, []);

  const handleStatus = async (id: string, status: 'reviewed' | 'dismissed') => {
    await aiService.updateInsightStatus(id, status);
    load(false);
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
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              AI Autonomous Insight Center
            </h2>
            <Badge variant="violet" size="sm" dot>Deduplicated Telemetry</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Automatically generated, evidence-verified insights across sales shifts, category drivers, ML forecasts, and data quality.
          </p>
        </div>

        <Button size="sm" variant="outline" leftIcon={<RefreshCw className="w-3.5 h-3.5" />} onClick={() => load(true)} isLoading={loading}>
          Scan & Refresh Insights
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {insights.map((ins) => (
          <div key={ins.insight_id} className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col justify-between space-y-4">
            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Badge variant={ins.severity === 'Critical' || ins.severity === 'High' ? 'error' : ins.severity === 'Medium' ? 'warning' : 'info'} size="sm">
                    {ins.severity}
                  </Badge>
                  <Badge variant="default" size="sm">{ins.insight_category}</Badge>
                </div>
                <Badge variant={ins.review_status === 'reviewed' ? 'success' : ins.review_status === 'dismissed' ? 'default' : 'violet'} size="sm">
                  {ins.review_status}
                </Badge>
              </div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{ins.title}</h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">{ins.summary}</p>
              <p className="text-2xs text-slate-400">
                <strong>Recommended Investigation:</strong> {ins.recommended_investigation}
              </p>
            </div>

            <div className="pt-3 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between text-2xs text-slate-400">
              <span className="font-mono">{ins.source_reference}</span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleStatus(ins.insight_id, 'reviewed')}
                  className="text-emerald-600 hover:underline flex items-center gap-1"
                >
                  <CheckCircle className="w-3.5 h-3.5" /> Mark Reviewed
                </button>
                <button
                  onClick={() => handleStatus(ins.insight_id, 'dismissed')}
                  className="text-slate-500 hover:underline flex items-center gap-1"
                >
                  <XCircle className="w-3.5 h-3.5" /> Dismiss
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </motion.div>
  );
};
