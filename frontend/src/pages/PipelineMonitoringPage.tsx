import React from 'react';
import { motion } from 'framer-motion';
import { Activity, Play, CheckCircle2, RotateCw } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';
import { DataTable } from '@/components/ui/DataTable';
import type { TableColumn } from '@/types';

interface PipelineRunRow extends Record<string, unknown> {
  runId: string;
  triggeredAt: string;
  mode: string;
  duration: string;
  recordsLoaded: string;
  status: 'Completed' | 'Running' | 'Failed';
}

const RUNS: PipelineRunRow[] = [
  { runId: 'run-9f82d1', triggeredAt: '2026-11-23 09:30:15', mode: 'Full Pipeline', duration: '42.3s', recordsLoaded: '1,530,123', status: 'Completed' },
  { runId: 'run-8c71b4', triggeredAt: '2026-11-22 18:00:00', mode: 'Incremental Ingestion', duration: '8.1s', recordsLoaded: '4,210', status: 'Completed' },
  { runId: 'run-7a60a2', triggeredAt: '2026-11-22 06:00:00', mode: 'Incremental Ingestion', duration: '7.9s', recordsLoaded: '3,890', status: 'Completed' },
];

export const PipelineMonitoringPage: React.FC = () => {
  const columns: TableColumn<PipelineRunRow>[] = [
    { key: 'runId', label: 'Run ID', render: (val) => <span className="font-mono text-2xs font-semibold">{String(val)}</span> },
    { key: 'triggeredAt', label: 'Triggered Timestamp', sortable: true },
    { key: 'mode', label: 'Execution Mode' },
    { key: 'duration', label: 'Duration', align: 'right' },
    { key: 'recordsLoaded', label: 'Records Ingested', align: 'right' },
    {
      key: 'status',
      label: 'Execution Status',
      render: (val) => <Badge variant="success" dot>{String(val)}</Badge>,
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            Pipeline Execution & Telemetry Logs
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Real-time pipeline run tracking stored in PostgreSQL <code className="text-blue-500">monitoring.pipeline_runs</code>.
          </p>
        </div>
        <Badge variant="success" dot size="md">Telemetry Service Active</Badge>
      </div>

      <DataTable columns={columns} data={RUNS} />
    </motion.div>
  );
};
