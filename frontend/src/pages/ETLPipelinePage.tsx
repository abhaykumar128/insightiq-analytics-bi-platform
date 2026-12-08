import React, { useState } from 'react';
import { motion } from 'framer-motion';
import {
  GitBranch,
  Play,
  CheckCircle2,
  AlertCircle,
  Clock,
  Layers,
  ArrowRight,
  RotateCw,
  FileSpreadsheet,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { ConfirmationDialog } from '@/components/ui/ConfirmationDialog';
import {
  dataManagementService,
  type PipelineExecution,
  type PipelineStageInfo,
} from '@/services/dataManagementService';
import { formatNumber } from '@/utils/formatters';

export const ETLPipelinePage: React.FC = () => {
  const [pipelineData, setPipelineData] = useState<PipelineExecution>(
    dataManagementService.getPipelineExecution()
  );
  const [isConfirmOpen, setIsConfirmOpen] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [activeStageIndex, setActiveStageIndex] = useState<number | null>(null);

  const handleTriggerPipeline = () => {
    setIsConfirmOpen(false);
    setIsRunning(true);
    setActiveStageIndex(0);

    // Simulate stepping through stages: Extract -> Profile -> Clean -> Validate -> Transform -> Load
    let idx = 0;
    const interval = setInterval(() => {
      idx += 1;
      if (idx >= pipelineData.stages.length) {
        clearInterval(interval);
        setIsRunning(false);
        setActiveStageIndex(null);
        setPipelineData((prev) => ({
          ...prev,
          status: 'Completed',
          startTime: new Date().toLocaleTimeString(),
        }));
      } else {
        setActiveStageIndex(idx);
      }
    }, 800);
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
          <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
            ETL Pipeline Orchestration
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            End-to-end Python & Pandas dimensional ETL pipeline converting raw Olist CSVs into structured analytics schemas.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="primary"
            leftIcon={isRunning ? <RotateCw className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
            onClick={() => setIsConfirmOpen(true)}
            isLoading={isRunning}
          >
            {isRunning ? 'Pipeline Executing...' : 'Run Pipeline'}
          </Button>
        </div>
      </div>

      {/* Execution Telemetry Card */}
      <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 dark:border-charcoal-800 gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center">
              <GitBranch className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs text-slate-400 font-mono">Run Identifier</p>
              <h3 className="text-sm font-bold font-mono text-slate-900 dark:text-slate-100">
                {pipelineData.executionId}
              </h3>
            </div>
          </div>

          <Badge
            variant={isRunning ? 'info' : pipelineData.status === 'Completed' ? 'success' : 'default'}
            size="md"
            dot
          >
            {isRunning ? 'Executing Active Stage' : `Status: ${pipelineData.status}`}
          </Badge>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4">
          <div>
            <span className="text-2xs font-semibold uppercase text-slate-400">Trigger Timestamp</span>
            <p className="text-sm font-semibold text-slate-800 dark:text-slate-200 mt-0.5">
              {pipelineData.startTime}
            </p>
          </div>
          <div>
            <span className="text-2xs font-semibold uppercase text-slate-400">Total Run Duration</span>
            <p className="text-sm font-semibold text-slate-800 dark:text-slate-200 mt-0.5">
              {pipelineData.duration}
            </p>
          </div>
          <div>
            <span className="text-2xs font-semibold uppercase text-slate-400">Processed Records</span>
            <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-400 mt-0.5">
              {formatNumber(pipelineData.processedRecords)} rows
            </p>
          </div>
          <div>
            <span className="text-2xs font-semibold uppercase text-slate-400">Quarantined / Failed</span>
            <p className="text-sm font-semibold text-rose-500 mt-0.5">
              {pipelineData.failedRecords} rows
            </p>
          </div>
        </div>
      </div>

      {/* Visual Pipeline Stages: Extract -> Profile -> Clean -> Validate -> Transform -> Load */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
          Sequential Pipeline Pipeline Flow
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-6 gap-3">
          {pipelineData.stages.map((stage, idx) => {
            const isStageActive = activeStageIndex === idx;
            const isStageDone = activeStageIndex === null || activeStageIndex > idx;

            return (
              <div
                key={stage.id}
                className={`p-4 rounded-xl border transition-all duration-200 flex flex-col justify-between space-y-3 ${
                  isStageActive
                    ? 'border-blue-500 bg-blue-50/40 dark:bg-blue-950/30 shadow-md ring-2 ring-blue-500/20'
                    : isStageDone
                    ? 'border-emerald-200 dark:border-emerald-900/40 bg-white dark:bg-charcoal-900 shadow-sm'
                    : 'border-slate-200 dark:border-charcoal-800 bg-slate-50/50 dark:bg-charcoal-900/40 opacity-60'
                }`}
              >
                <div className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-2xs font-bold font-mono text-slate-400">
                      STAGE {stage.order}
                    </span>
                    {isStageActive ? (
                      <RotateCw className="w-3.5 h-3.5 text-blue-500 animate-spin" />
                    ) : isStageDone ? (
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                    ) : (
                      <Clock className="w-3.5 h-3.5 text-slate-400" />
                    )}
                  </div>
                  <h4 className="text-xs font-bold text-slate-900 dark:text-slate-100">
                    {stage.name}
                  </h4>
                  <p className="text-2xs text-slate-500 dark:text-slate-400 leading-tight line-clamp-2">
                    {stage.description}
                  </p>
                </div>

                <div className="pt-2 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between text-2xs text-slate-400 font-mono">
                  <span>{stage.duration}</span>
                  <Badge variant={isStageActive ? 'info' : 'success'} size="sm">
                    {isStageActive ? 'Active' : 'Done'}
                  </Badge>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Confirmation Modal */}
      <ConfirmationDialog
        isOpen={isConfirmOpen}
        onClose={() => setIsConfirmOpen(false)}
        onConfirm={handleTriggerPipeline}
        title="Execute ETL Pipeline?"
        message="This will re-run extraction on 9 CSV datasets, calculate data quality scores, and execute idempotent upserts into PostgreSQL warehouse facts and dimensions."
        confirmLabel="Trigger Execution"
        cancelLabel="Cancel"
      />
    </motion.div>
  );
};
