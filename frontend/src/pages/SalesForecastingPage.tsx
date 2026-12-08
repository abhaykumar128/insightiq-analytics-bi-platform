import React, { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine,
} from 'recharts';
import { Download, TrendingUp, SlidersHorizontal } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Select } from '@/components/ui/Select';
import { ChartCard } from '@/charts';
import { PageHelpButton } from '@/components/onboarding/PageHelpButton';
import { mlService } from '@/services/mlService';
import { useWorkspace } from '@/context/WorkspaceContext';
import { formatCurrency, formatNumber } from '@/utils/formatters';

const CATEGORIES = [
  { value: 'ALL', label: 'All Categories' },
  { value: 'health_beauty', label: 'Health & Beauty' },
  { value: 'watches_gifts', label: 'Watches & Gifts' },
  { value: 'bed_bath_table', label: 'Bed Bath & Table' },
  { value: 'sports_leisure', label: 'Sports & Leisure' },
  { value: 'computers_accessories', label: 'Computers & Accessories' },
];

const REGIONS = [
  { value: 'ALL', label: 'All Brazilian States' },
  { value: 'SP', label: 'SP - São Paulo' },
  { value: 'RJ', label: 'RJ - Rio de Janeiro' },
  { value: 'MG', label: 'MG - Minas Gerais' },
  { value: 'RS', label: 'RS - Rio Grande do Sul' },
  { value: 'PR', label: 'PR - Paraná' },
];

export const SalesForecastingPage: React.FC = () => {
  const {
    forecastTargetMetric: targetMetric,
    setForecastTargetMetric: setTargetMetric,
    forecastHorizonDays: horizonDays,
    setForecastHorizonDays: setHorizonDays,
    forecastCategory: category,
    setForecastCategory: setCategory,
    forecastRegion: region,
    setForecastRegion: setRegion,
    forecastModelType: modelType,
    setForecastModelType: setModelType,
    forecastCache: data,
    setForecastCache: setData,
  } = useWorkspace();
  const [loading, setLoading] = useState(data === null);
  const [error, setError] = useState<string | null>(null);

  const dimensionType = category !== 'ALL' ? 'category' : region !== 'ALL' ? 'region' : 'global';
  const dimensionValue = category !== 'ALL' ? category : region !== 'ALL' ? region : 'ALL';

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      setError(null);
      const res = await mlService.getForecasts({
        target_metric: targetMetric,
        horizon_days: horizonDays,
        dimension_type: dimensionType,
        dimension_value: dimensionValue,
        model_type: modelType === 'auto' ? undefined : modelType,
      });
      if (!active) return;
      if (!res.success || !res.data) {
        setError(res.message || 'Unable to load forecasts from ML backend.');
      } else {
        setData(res.data);
      }
      setLoading(false);
    };
    load();
    return () => {
      active = false;
    };
  }, [targetMetric, horizonDays, dimensionType, dimensionValue, modelType]);

  const chartData = useMemo(() => {
    if (!data) return [];
    const hist = data.historical.map((h) => ({
      date: h.metric_date,
      actual: h.actual_value,
      predicted: null as number | null,
      interval: null as [number, number] | null,
    }));
    const lastHist = data.historical[data.historical.length - 1];
    const fc = data.forecasts.map((f) => ({
      date: f.forecast_date,
      actual: null as number | null,
      predicted: f.predicted_value,
      interval: [f.lower_bound, f.upper_bound] as [number, number],
    }));
    // Bridge visual connector without mixing data arrays
    if (lastHist && fc.length > 0) {
      return [...hist, ...fc];
    }
    return [...hist, ...fc];
  }, [data]);

  const forecastCutoffDate = data?.historical?.[data.historical.length - 1]?.metric_date;

  const handleDownloadCSV = () => {
    if (!data) return;
    const header = 'date,record_type,value,lower_bound,upper_bound\n';
    const histRows = data.historical.map((h) => `${h.metric_date},HISTORICAL_ACTUAL,${h.actual_value},,`).join('\n');
    const fcRows = data.forecasts
      .map((f) => `${f.forecast_date},ML_FORECAST,${f.predicted_value},${f.lower_bound},${f.upper_bound}`)
      .join('\n');
    const blob = new Blob([header + histRows + '\n' + fcRows], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `ml_forecast_${targetMetric}_${horizonDays}d_${dimensionValue}.csv`;
    link.click();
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
              AI-Powered Sales & Demand Forecasting
            </h2>
            {data && (
              <Badge variant="violet" size="sm" dot>
                {data.model_name}
              </Badge>
            )}
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Historical observations strictly separated from future ML forecasts and empirical 90% residual prediction intervals.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <PageHelpButton pageId="sales-forecasting" />
          <Button
            size="sm"
            variant="primary"
            leftIcon={<Download className="w-3.5 h-3.5" />}
            onClick={handleDownloadCSV}
            disabled={!data}
          >
            Download Forecast CSV
          </Button>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <Select
          label="Target Metric"
          value={targetMetric}
          onChange={(e) => setTargetMetric(e.target.value as 'revenue' | 'orders')}
          options={[
            { value: 'revenue', label: 'Sales Revenue (BRL)' },
            { value: 'orders', label: 'Order Volume' },
          ]}
        />
        <Select
          label="Forecast Horizon"
          value={String(horizonDays)}
          onChange={(e) => setHorizonDays(Number(e.target.value))}
          options={[
            { value: '7', label: 'Next 7 Days' },
            { value: '14', label: 'Next 14 Days' },
            { value: '30', label: 'Next 30 Days' },
            { value: '90', label: 'Next 90 Days' },
          ]}
        />
        <Select
          label="Model Selection"
          value={modelType}
          onChange={(e) => setModelType(e.target.value)}
          options={[
            { value: 'auto', label: 'Active Best Model (Auto)' },
            { value: 'xgboost', label: 'XGBoost Regressor (Tuned)' },
            { value: 'lstm', label: 'PyTorch LSTM Neural Net' },
            { value: 'statistical_baseline', label: 'Seasonal Naive Baseline' },
          ]}
        />
        <Select
          label="Category Filter"
          value={category}
          onChange={(e) => {
            setCategory(e.target.value);
            if (e.target.value !== 'ALL') setRegion('ALL');
          }}
          options={CATEGORIES}
        />
        <Select
          label="Regional Filter"
          value={region}
          onChange={(e) => {
            setRegion(e.target.value);
            if (e.target.value !== 'ALL') setCategory('ALL');
          }}
          options={REGIONS}
        />
      </div>

      {error && (
        <div className="p-4 rounded-xl border border-rose-300 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/30 text-xs text-rose-700 dark:text-rose-200">
          {error}
        </div>
      )}

      <ChartCard
        title={`Historical Actuals vs ${horizonDays}-Day ML Forecast (${dimensionValue})`}
        subtitle="Solid blue: verified historical actuals | Dashed violet: future predictions | Shaded band: 90% empirical residual interval"
        heightClass="h-96"
        isLoading={loading}
      >
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={chartData} margin={{ top: 10, right: 20, left: 10, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.2} />
            <XAxis dataKey="date" tick={{ fontSize: 10 }} minTickGap={25} />
            <YAxis
              tick={{ fontSize: 10 }}
              tickFormatter={(v) =>
                targetMetric === 'revenue' ? `R$${(Number(v) / 1000).toFixed(0)}k` : String(Math.round(Number(v)))
              }
            />
            <Tooltip
              formatter={(value: unknown, name: string) => {
                if (Array.isArray(value)) {
                  const fmt = (n: number) => (targetMetric === 'revenue' ? formatCurrency(n) : formatNumber(n));
                  return [`${fmt(value[0])} – ${fmt(value[1])}`, '90% Interval'];
                }
                const num = Number(value);
                return [targetMetric === 'revenue' ? formatCurrency(num) : formatNumber(num), name];
              }}
            />
            <Legend />
            {forecastCutoffDate && (
              <ReferenceLine x={forecastCutoffDate} stroke="#64748b" strokeDasharray="4 4" label={{ value: 'Forecast Start', fontSize: 10 }} />
            )}
            <Area type="monotone" dataKey="interval" fill="#8b5cf6" fillOpacity={0.18} stroke="none" name="90% Prediction Interval" />
            <Line type="monotone" dataKey="actual" stroke="#3b82f6" strokeWidth={2} dot={false} name="Historical Actual" connectNulls={false} />
            <Line
              type="monotone"
              dataKey="predicted"
              stroke="#8b5cf6"
              strokeWidth={2.5}
              strokeDasharray="6 3"
              dot={false}
              name="ML Forecast"
              connectNulls={false}
            />
          </ComposedChart>
        </ResponsiveContainer>
      </ChartCard>
    </motion.div>
  );
};
