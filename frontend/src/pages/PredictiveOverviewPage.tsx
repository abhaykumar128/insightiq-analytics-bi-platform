import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  BrainCircuit,
  TrendingUp,
  ShoppingBag,
  AlertTriangle,
  Cpu,
  Clock,
  ArrowRight,
  RefreshCw,
} from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { mlService, type ForecastPayload, type MLMonitoringPayload, type AnomalyRecord } from '@/services/mlService';
import { formatCurrency, formatNumber } from '@/utils/formatters';

export const PredictiveOverviewPage: React.FC = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [revForecast, setRevForecast] = useState<ForecastPayload | null>(null);
  const [ordForecast, setOrdForecast] = useState<ForecastPayload | null>(null);
  const [monitoring, setMonitoring] = useState<MLMonitoringPayload | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalyRecord[]>([]);
  const [severityCounts, setSeverityCounts] = useState<Record<string, number>>({});

  const loadData = async () => {
    setLoading(true);
    setError(null);
    const [revRes, ordRes, monRes, anomRes] = await Promise.all([
      mlService.getForecasts({ target_metric: 'revenue', horizon_days: 30 }),
      mlService.getForecasts({ target_metric: 'orders', horizon_days: 30 }),
      mlService.getMonitoring(),
      mlService.listAnomalies(),
    ]);

    if (!revRes.success && !monRes.success) {
      setError('ML Engine API is offline. Start the FastAPI backend on port 8000 to view live trained forecasts and anomalies.');
      setLoading(false);
      return;
    }

    if (revRes.success) setRevForecast(revRes.data);
    if (ordRes.success) setOrdForecast(ordRes.data);
    if (monRes.success) setMonitoring(monRes.data);
    if (anomRes.success && anomRes.data) {
      setAnomalies(anomRes.data.anomalies || []);
      setSeverityCounts(anomRes.data.severity_counts || {});
    }
    setLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const totalPredRevenue = revForecast
    ? revForecast.forecasts.reduce((acc, p) => acc + p.predicted_value, 0)
    : 0;

  const last30ActualRevenue = revForecast
    ? revForecast.historical.slice(-30).reduce((acc, p) => acc + p.actual_value, 0)
    : 0;

  const projectedGrowthPct =
    last30ActualRevenue > 0 ? ((totalPredRevenue - last30ActualRevenue) / last30ActualRevenue) * 100 : 0;

  const totalPredOrders = ordForecast
    ? Math.round(ordForecast.forecasts.reduce((acc, p) => acc + p.predicted_value, 0))
    : 0;

  const activeRevModel = monitoring?.active_revenue_model;
  const highSeverityCount = (severityCounts.High || 0) + (severityCounts.Critical || 0);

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
              AI & Predictive Analytics Overview
            </h2>
            <Badge variant="violet" size="sm" dot>
              ML Engine Active
            </Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Proactive revenue forecasting, unsupervised business anomaly detection, SHAP explainability, and MLOps telemetry.
          </p>
        </div>

        <Button
          size="sm"
          variant="outline"
          leftIcon={<RefreshCw className="w-3.5 h-3.5" />}
          onClick={loadData}
          isLoading={loading}
        >
          Refresh ML Outputs
        </Button>
      </div>

      {error && (
        <div className="p-4 rounded-xl border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/30 text-xs text-amber-800 dark:text-amber-200 flex items-center justify-between gap-4">
          <span>{error}</span>
          <Button size="sm" variant="outline" onClick={loadData}>
            Retry
          </Button>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3.5">
        <KPICard
          label="30-Day Predicted Revenue"
          value={revForecast ? formatCurrency(totalPredRevenue) : '—'}
          change={Number(projectedGrowthPct.toFixed(1))}
          changeLabel="vs prior 30d actual"
          trend={projectedGrowthPct >= 0 ? 'up' : 'down'}
          icon={<TrendingUp className="w-4 h-4" />}
          isLoading={loading}
        />
        <KPICard
          label="30-Day Predicted Orders"
          value={ordForecast ? formatNumber(totalPredOrders) : '—'}
          subtitle="Next 30 days horizon"
          icon={<ShoppingBag className="w-4 h-4" />}
          isLoading={loading}
        />
        <KPICard
          label="Forecasted Growth"
          value={revForecast ? `${projectedGrowthPct >= 0 ? '+' : ''}${projectedGrowthPct.toFixed(2)}%` : '—'}
          subtitle="Rolling 30d projection"
          icon={<BrainCircuit className="w-4 h-4" />}
          isLoading={loading}
        />
        <KPICard
          label="Detected Anomalies"
          value={anomalies.length}
          subtitle={`${highSeverityCount} high/critical severity`}
          icon={<AlertTriangle className="w-4 h-4" />}
          isLoading={loading}
        />
        <KPICard
          label="Active Revenue Model"
          value={activeRevModel ? activeRevModel.model_type.toUpperCase() : '—'}
          subtitle={activeRevModel ? `WAPE ${activeRevModel.val_metrics?.wape ?? '—'}%` : 'Unregistered'}
          icon={<Cpu className="w-4 h-4" />}
          isLoading={loading}
        />
        <KPICard
          label="Last Training Run"
          value={activeRevModel?.registered_at ? new Date(activeRevModel.registered_at).toLocaleDateString() : '—'}
          subtitle={activeRevModel?.model_version || 'No version'}
          icon={<Clock className="w-4 h-4" />}
          isLoading={loading}
        />
      </div>

      {/* Quick Navigation Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Recent Business Anomaly Alerts
            </h3>
            <Button
              size="sm"
              variant="ghost"
              rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
              onClick={() => navigate('/anomaly-monitor')}
            >
              Investigate All
            </Button>
          </div>
          <div className="space-y-2">
            {anomalies.slice(0, 4).map((a) => (
              <div
                key={a.anomaly_id}
                onClick={() => navigate('/anomaly-monitor')}
                className="p-3 rounded-lg border border-slate-100 dark:border-charcoal-800 hover:border-blue-400 cursor-pointer flex items-center justify-between gap-2 transition-colors"
              >
                <div className="min-w-0">
                  <p className="text-xs font-semibold text-slate-800 dark:text-slate-200 truncate">
                    {a.metric_label} ({a.percentage_deviation >= 0 ? '+' : ''}{a.percentage_deviation}%)
                  </p>
                  <p className="text-2xs text-slate-400 font-mono">{a.metric_date} • {a.detection_method}</p>
                </div>
                <Badge
                  variant={a.severity === 'Critical' || a.severity === 'High' ? 'error' : a.severity === 'Medium' ? 'warning' : 'info'}
                  size="sm"
                >
                  {a.severity}
                </Badge>
              </div>
            ))}
            {!loading && anomalies.length === 0 && (
              <p className="text-xs text-slate-400 py-4 text-center">No anomalies detected in current window.</p>
            )}
          </div>
        </div>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
              Predictive Modules
            </h3>
            <Badge variant="default" size="sm">{revForecast?.data_source || 'warehouse'}</Badge>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {[
              { title: 'Sales Forecasting', desc: '7d/14d/30d/90d curves & intervals', path: '/sales-forecasting' },
              { title: 'Anomaly Monitor', desc: 'Rolling Z-score & Isolation Forest', path: '/anomaly-monitor' },
              { title: 'Explainable AI', desc: 'SHAP global & local attribution', path: '/explainable-ai' },
              { title: 'ML Model Management', desc: 'MAE/RMSE comparison & drift PSI', path: '/ml-models' },
            ].map((item) => (
              <button
                key={item.path}
                onClick={() => navigate(item.path)}
                className="p-3 rounded-lg border border-slate-200 dark:border-charcoal-800 hover:border-blue-500 text-left transition-colors"
              >
                <p className="text-xs font-bold text-slate-900 dark:text-slate-100">{item.title}</p>
                <p className="text-2xs text-slate-500 mt-0.5">{item.desc}</p>
              </button>
            ))}
          </div>
        </div>
      </div>
    </motion.div>
  );
};
