import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Cpu, Play, RotateCcw, Activity, CheckCircle2 } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { DataTable } from '@/components/ui/DataTable';
import { mlService, type MLModelSummary } from '@/services/mlService';
import { useWorkspace } from '@/context/WorkspaceContext';
import type { TableColumn } from '@/types';

export const MLModelManagementPage: React.FC = () => {
  const {
    mlModelsCache: models,
    setMlModelsCache: setModels,
    mlMonitoringCache: monitoring,
    setMlMonitoringCache: setMonitoring,
    mlTrainingJobId: trainingJobId,
    setMlTrainingJobId: setTrainingJobId,
    mlJobStatus: jobStatus,
    setMlJobStatus: setJobStatus,
  } = useWorkspace();
  const [loading, setLoading] = useState(models.length === 0);

  const loadAll = async () => {
    setLoading(true);
    const [mRes, monRes] = await Promise.all([mlService.getModels(), mlService.getMonitoring()]);
    if (mRes.success && mRes.data) setModels(mRes.data);
    if (monRes.success && monRes.data) setMonitoring(monRes.data);
    setLoading(false);
  };

  useEffect(() => {
    if (models.length === 0) {
      loadAll();
    }
  }, []);

  const handleRetrain = async () => {
    const res = await mlService.triggerTraining({ target_metric: 'revenue', horizon_days: 30, force_retrain: true });
    if (res.success && res.data) {
      setTrainingJobId(res.data.job_id);
      setJobStatus(`${res.data.status} (${res.data.progress_pct}%)`);
      const timer = setInterval(async () => {
        const st = await mlService.getTrainingStatus(res.data.job_id);
        if (st.success && st.data) {
          setJobStatus(`${st.data.status}: ${st.data.current_stage || ''} (${st.data.progress_pct}%)`);
          if (st.data.status === 'completed' || st.data.status === 'failed' || st.data.status === 'skipped') {
            clearInterval(timer);
            setTrainingJobId(null);
            loadAll();
          }
        }
      }, 1500);
    }
  };

  const handleRollback = async (model: MLModelSummary) => {
    await mlService.rollbackModel(model.model_id, model.target_metric);
    loadAll();
  };

  const columns: TableColumn<MLModelSummary>[] = [
    {
      key: 'model_name',
      label: 'Model Name',
      render: (val, row) => (
        <div>
          <p className="font-semibold text-xs text-slate-900 dark:text-slate-100">{String(val)}</p>
          <p className="text-2xs font-mono text-slate-400">{row.model_id}</p>
        </div>
      ),
    },
    { key: 'target_metric', label: 'Target', render: (val) => <Badge variant="default" size="sm">{String(val)}</Badge> },
    { key: 'model_version', label: 'Version', render: (val) => <span className="font-mono text-2xs">{String(val)}</span> },
    {
      key: 'val_metrics',
      label: 'Val MAE / RMSE',
      render: (_val, row) => (
        <span className="font-mono text-xs">
          {row.val_metrics?.mae?.toLocaleString() ?? '—'} / {row.val_metrics?.rmse?.toLocaleString() ?? '—'}
        </span>
      ),
    },
    {
      key: 'test_metrics',
      label: 'Test WAPE',
      render: (_val, row) => (
        <span className="font-mono text-xs font-semibold text-blue-500">
          {row.test_metrics?.wape !== undefined ? `${row.test_metrics.wape}%` : '—'}
        </span>
      ),
    },
    {
      key: 'is_active',
      label: 'Status',
      render: (val, row) => (
        <div className="flex items-center gap-2">
          <Badge variant={val ? 'success' : 'default'} size="sm" dot={Boolean(val)}>
            {val ? 'Active' : row.status}
          </Badge>
          {!val && (
            <button
              onClick={() => handleRollback(row)}
              className="text-2xs text-blue-500 hover:underline flex items-center gap-1"
              title="Promote / Rollback to this model version"
            >
              <RotateCcw className="w-3 h-3" /> Activate
            </button>
          )}
        </div>
      ),
    },
  ];

  const latestDrift = monitoring?.drift_reports?.[0];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            ML Model Management & MLOps Registry
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Chronological validation comparison, model versioning, rollback controls, and PSI data drift reports.
          </p>
        </div>

        <Button
          size="sm"
          variant="primary"
          leftIcon={<Play className="w-3.5 h-3.5" />}
          onClick={handleRetrain}
          isLoading={Boolean(trainingJobId)}
        >
          {trainingJobId ? 'Training Running...' : 'Trigger Full Retraining'}
        </Button>
      </div>

      {jobStatus && (
        <div className="p-3.5 rounded-xl border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-950/30 text-xs text-blue-800 dark:text-blue-200 flex items-center gap-2">
          <Activity className="w-4 h-4 animate-pulse" />
          <span>Training Worker Status: <strong>{jobStatus}</strong></span>
        </div>
      )}

      <DataTable columns={columns} data={models} pageSize={10} striped isLoading={loading} />

      {latestDrift && (
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                Latest Feature Data Drift Report (PSI)
              </h3>
              <p className="text-2xs text-slate-400 font-mono">
                {latestDrift.drift_id} • Threshold PSI ≥ {latestDrift.psi_threshold}
              </p>
            </div>
            <Badge variant={latestDrift.overall_drift_detected ? 'warning' : 'success'} size="sm" dot>
              {latestDrift.overall_drift_detected ? 'Distribution Shift Detected' : 'Distribution Stable'}
            </Badge>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            {Object.entries(latestDrift.feature_drift_details).map(([feat, detail]) => (
              <div key={feat} className="p-3 rounded-lg border border-slate-100 dark:border-charcoal-800 text-xs space-y-1">
                <p className="font-mono text-2xs font-bold text-slate-700 dark:text-slate-200 truncate">{feat}</p>
                <p className="text-xs font-semibold">PSI: {detail.psi.toFixed(4)}</p>
                <p className="text-2xs text-slate-400">
                  Ref: {detail.reference_mean} → Cur: {detail.current_mean}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  );
};
