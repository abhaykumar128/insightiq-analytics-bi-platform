import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from 'recharts';
import { Sparkles, Info, AlertCircle } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import { ChartCard } from '@/charts';
import { mlService, type GlobalShapFeature, type LocalShapExplanation, type ForecastPoint } from '@/services/mlService';

export const ExplainableAIPage: React.FC = () => {
  const [globalFeatures, setGlobalFeatures] = useState<GlobalShapFeature[]>([]);
  const [disclaimer, setDisclaimer] = useState<string>('');
  const [modelName, setModelName] = useState<string>('XGBoost Regressor');
  const [forecasts, setForecasts] = useState<ForecastPoint[]>([]);
  const [selectedPredId, setSelectedPredId] = useState<string>('');
  const [localExp, setLocalExp] = useState<LocalShapExplanation | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      const [gRes, fRes] = await Promise.all([
        mlService.getGlobalExplainability(),
        mlService.getForecasts({ target_metric: 'revenue', horizon_days: 14, model_type: 'xgboost' }),
      ]);
      if (gRes.success && gRes.data) {
        setGlobalFeatures(gRes.data.global_importance || []);
        setDisclaimer(gRes.data.disclaimer || '');
        setModelName(gRes.data.model_name || 'XGBoost Regressor');
      }
      if (fRes.success && fRes.data && fRes.data.forecasts.length > 0) {
        setForecasts(fRes.data.forecasts);
        const firstId = fRes.data.forecasts[0].prediction_id;
        setSelectedPredId(firstId);
        const lRes = await mlService.getPredictionExplainability(firstId);
        if (lRes.success && lRes.data) {
          setLocalExp(lRes.data);
        }
      }
      setLoading(false);
    };
    load();
  }, []);

  const handlePredChange = async (predId: string) => {
    setSelectedPredId(predId);
    const lRes = await mlService.getPredictionExplainability(predId);
    if (lRes.success && lRes.data) {
      setLocalExp(lRes.data);
    }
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
              Explainable AI (SHAP Feature Attribution)
            </h2>
            <Badge variant="violet" size="sm" dot>
              {modelName}
            </Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Global SHAP importance and per-forecast positive/negative feature contributions.
          </p>
        </div>
      </div>

      {disclaimer && (
        <div className="p-3.5 rounded-xl border border-blue-200 dark:border-blue-900/50 bg-blue-50/50 dark:bg-blue-950/20 flex items-start gap-2.5 text-xs text-blue-800 dark:text-blue-300">
          <Info className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{disclaimer}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Global SHAP Feature Importance"
          subtitle="Mean absolute SHAP contribution across validation/test observations"
          heightClass="h-96"
          isLoading={loading}
        >
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={globalFeatures.slice(0, 10)}
              layout="vertical"
              margin={{ top: 5, right: 25, left: 10, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis type="number" tick={{ fontSize: 10 }} />
              <YAxis type="category" dataKey="label" width={160} tick={{ fontSize: 10 }} />
              <Tooltip formatter={(val: unknown) => [`${Number(val).toFixed(2)}`, 'Mean |SHAP|']} />
              <Bar dataKey="mean_abs_shap" fill="#6366f1" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                Individual Prediction Explanation
              </h3>
              <p className="text-2xs text-slate-400">Select a forecast date to inspect local SHAP drivers</p>
            </div>
            <div className="w-48">
              <Select
                value={selectedPredId}
                onChange={(e) => handlePredChange(e.target.value)}
                options={forecasts.map((f) => ({
                  value: f.prediction_id,
                  label: `${f.forecast_date} (R$ ${Math.round(f.predicted_value).toLocaleString()})`,
                }))}
              />
            </div>
          </div>

          {localExp && (
            <div className="space-y-3">
              <p className="text-xs text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-charcoal-950 p-3 rounded-lg leading-relaxed">
                {localExp.narrative}
              </p>
              <div className="space-y-1.5 max-h-60 overflow-y-auto">
                {localExp.top_contributions.map((c) => (
                  <div key={c.feature} className="flex items-center justify-between text-xs p-2 rounded border border-slate-100 dark:border-charcoal-800">
                    <span className="font-medium text-slate-700 dark:text-slate-200">{c.label}</span>
                    <span className={`font-mono font-semibold ${c.shap_value >= 0 ? 'text-emerald-600' : 'text-rose-500'}`}>
                      {c.shap_value >= 0 ? '+' : ''}{c.shap_value.toLocaleString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Model Limitations */}
      <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
        <div className="flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-amber-500" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 dark:text-slate-200">
            Model & Explainability Limitations
          </h3>
        </div>
        <ul className="text-xs text-slate-500 dark:text-slate-400 list-disc list-inside space-y-1">
          <li>Recursive multi-step forecasts accumulate uncertainty over longer horizons (30d–90d).</li>
          <li>Exogenous unrecorded marketing campaigns or carrier strikes are not known ahead of time unless logged in calendar flags.</li>
          <li>SHAP values measure predictive attribution, not causal impact of business interventions.</li>
        </ul>
      </div>
    </motion.div>
  );
};
