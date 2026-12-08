import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { AlertTriangle, Search, ShieldAlert, CheckCircle2, Info, Play } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { Select } from '@/components/ui/Select';
import { mlService, type AnomalyRecord } from '@/services/mlService';
import { useWorkspace } from '@/context/WorkspaceContext';

export const BusinessAnomalyMonitorPage: React.FC = () => {
  const {
    anomaliesCache: anomalies,
    setAnomaliesCache: setAnomalies,
    anomalySeverityFilter: severityFilter,
    setAnomalySeverityFilter: setSeverityFilter,
    selectedAnomaly,
    setSelectedAnomaly,
    anomalyInvestigation: investigation,
    setAnomalyInvestigation: setInvestigation,
  } = useWorkspace();
  const [loading, setLoading] = useState(anomalies.length === 0);
  const [detecting, setDetecting] = useState(false);

  const fetchAnomalies = async (sev: string) => {
    setLoading(true);
    const res = await mlService.listAnomalies(sev);
    if (res.success && res.data) {
      const list = res.data.anomalies || [];
      setAnomalies(list);
      if (list.length > 0 && !selectedAnomaly) {
        handleSelectAnomaly(list[0]);
      }
    }
    setLoading(false);
  };

  useEffect(() => {
    if (anomalies.length === 0 || severityFilter !== 'ALL') {
      fetchAnomalies(severityFilter);
    }
  }, [severityFilter]);

  const handleSelectAnomaly = async (anom: AnomalyRecord) => {
    setSelectedAnomaly(anom);
    setInvestigation(null);
    const res = await mlService.getAnomalyInvestigation(anom.anomaly_id);
    if (res.success && res.data) {
      setInvestigation(res.data);
    }
  };

  const handleRunScan = async () => {
    setDetecting(true);
    await mlService.detectAnomalies(25);
    await fetchAnomalies(severityFilter);
    setDetecting(false);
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
              Business Anomaly Monitor & Risk Investigation
            </h2>
            <Badge variant="warning" size="sm" dot>
              Unsupervised ML
            </Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Rolling statistical baselines & Isolation Forest detection with automated dimensional factor decomposition.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="w-40">
            <Select
              value={severityFilter}
              onChange={(e) => setSeverityFilter(e.target.value)}
              options={[
                { value: 'ALL', label: 'All Severities' },
                { value: 'Critical', label: 'Critical' },
                { value: 'High', label: 'High' },
                { value: 'Medium', label: 'Medium' },
                { value: 'Low', label: 'Low' },
              ]}
            />
          </div>
          <Button
            size="sm"
            variant="primary"
            leftIcon={<Play className="w-3.5 h-3.5" />}
            onClick={handleRunScan}
            isLoading={detecting}
          >
            Run Anomaly Scan
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Anomaly List */}
        <div className="lg:col-span-5 space-y-2.5 max-h-[650px] overflow-y-auto pr-1">
          {anomalies.map((a) => (
            <button
              key={a.anomaly_id}
              onClick={() => handleSelectAnomaly(a)}
              className={`w-full text-left p-4 rounded-xl border transition-all ${
                selectedAnomaly?.anomaly_id === a.anomaly_id
                  ? 'border-blue-500 bg-blue-50/40 dark:bg-blue-950/20'
                  : 'border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 hover:border-slate-300'
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <span className="text-xs font-bold text-slate-900 dark:text-slate-100">{a.metric_label}</span>
                <Badge
                  variant={a.severity === 'Critical' || a.severity === 'High' ? 'error' : a.severity === 'Medium' ? 'warning' : 'info'}
                  size="sm"
                >
                  {a.severity}
                </Badge>
              </div>
              <div className="flex items-center justify-between text-2xs text-slate-500 font-mono">
                <span>{a.metric_date}</span>
                <span className={a.percentage_deviation < 0 ? 'text-rose-500 font-semibold' : 'text-emerald-500 font-semibold'}>
                  {a.percentage_deviation >= 0 ? '+' : ''}{a.percentage_deviation}%
                </span>
              </div>
              <p className="text-2xs text-slate-400 mt-1">
                Observed: {a.observed_value.toLocaleString()} | Expected: {a.expected_min.toLocaleString()}–{a.expected_max.toLocaleString()}
              </p>
            </button>
          ))}
          {!loading && anomalies.length === 0 && (
            <div className="p-8 text-center rounded-xl border border-slate-200 dark:border-charcoal-800 text-xs text-slate-400">
              No anomalies found for this filter.
            </div>
          )}
        </div>

        {/* Investigation Report */}
        <div className="lg:col-span-7">
          {selectedAnomaly && investigation ? (
            <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-5">
              <div className="flex items-start justify-between gap-4 border-b border-slate-100 dark:border-charcoal-800 pb-4">
                <div>
                  <span className="text-2xs font-mono text-slate-400">{investigation.investigation_id}</span>
                  <h3 className="text-base font-bold text-slate-900 dark:text-slate-100 mt-0.5">
                    Automated Investigation Report
                  </h3>
                </div>
                <Badge variant="violet" size="sm">Score: {selectedAnomaly.anomaly_score.toFixed(2)}σ</Badge>
              </div>

              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed bg-slate-50 dark:bg-charcoal-950 p-3.5 rounded-lg">
                {investigation.summary}
              </p>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Ranked Contributing Factors
                </h4>
                <div className="space-y-2">
                  {investigation.contributing_factors.map((cf, idx) => (
                    <div key={idx} className="flex items-center justify-between p-2.5 rounded-lg border border-slate-100 dark:border-charcoal-800 text-xs">
                      <span className="font-medium text-slate-800 dark:text-slate-200">{cf.factor}</span>
                      <span className="font-mono text-slate-500">
                        {cf.observed_value} vs {cf.baseline_28d_avg} ({cf.pct_change >= 0 ? '+' : ''}{cf.pct_change}%)
                      </span>
                    </div>
                  ))}
                  {investigation.contributing_factors.length === 0 && (
                    <p className="text-xs text-slate-400">No secondary KPI shifted &gt;5% during this event.</p>
                  )}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Recommended Investigation Steps
                </h4>
                <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1.5 list-disc list-inside">
                  {investigation.recommended_actions.map((act, i) => (
                    <li key={i}>{act}</li>
                  ))}
                </ul>
              </div>

              <div className="p-3 rounded-lg bg-blue-50/50 dark:bg-blue-950/20 border border-blue-200/60 dark:border-blue-900/40 flex items-start gap-2 text-2xs text-blue-800 dark:text-blue-300">
                <Info className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{investigation.causal_disclaimer}</span>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center rounded-xl border border-slate-200 dark:border-charcoal-800 text-xs text-slate-400">
              Select an anomaly from the timeline to inspect its automated investigation report.
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
};
