import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Settings as SettingsIcon, Database, Shield, Bell, CheckCircle2, Save } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Badge } from '@/components/ui/Badge';

export const SettingsPage: React.FC = () => {
  const [dbHost, setDbHost] = useState('localhost');
  const [dbPort, setDbPort] = useState('5432');
  const [dbName, setDbName] = useState('analytics_warehouse');
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6 max-w-4xl"
    >
      <div>
        <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
          Platform Configuration & Settings
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Manage database connections, ingestion schedules, quality thresholds, and notification rules.
        </p>
      </div>

      {/* Database Connection */}
      <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-charcoal-800 pb-3">
          <div className="flex items-center gap-2.5">
            <Database className="w-4 h-4 text-blue-500" />
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
              PostgreSQL Warehouse Target
            </h3>
          </div>
          <Badge variant="success" size="sm" dot>Connected</Badge>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Input label="Host" value={dbHost} onChange={(e) => setDbHost(e.target.value)} size="sm" />
          <Input label="Port" value={dbPort} onChange={(e) => setDbPort(e.target.value)} size="sm" />
          <Input label="Database" value={dbName} onChange={(e) => setDbName(e.target.value)} size="sm" />
        </div>
      </div>

      {/* Pipeline Governance Settings */}
      <div className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
        <div className="flex items-center gap-2.5 border-b border-slate-100 dark:border-charcoal-800 pb-3">
          <Shield className="w-4 h-4 text-blue-500" />
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Data Quality Thresholds & Quarantine
          </h3>
        </div>

        <div className="space-y-3 text-xs text-slate-600 dark:text-slate-300">
          <div className="flex items-center justify-between py-2 border-b border-slate-100 dark:border-charcoal-800">
            <div>
              <p className="font-semibold text-slate-900 dark:text-slate-100">Minimum Composite Score</p>
              <p className="text-2xs text-slate-400">Pipeline aborts if quality falls below threshold</p>
            </div>
            <span className="font-mono font-bold text-slate-900 dark:text-slate-100">95.0%</span>
          </div>

          <div className="flex items-center justify-between py-2 border-b border-slate-100 dark:border-charcoal-800">
            <div>
              <p className="font-semibold text-slate-900 dark:text-slate-100">Automatic Primary Key Deduplication</p>
              <p className="text-2xs text-slate-400">Keep latest record by ingestion timestamp</p>
            </div>
            <Badge variant="success" size="sm">Enabled</Badge>
          </div>

          <div className="flex items-center justify-between py-2">
            <div>
              <p className="font-semibold text-slate-900 dark:text-slate-100">Orphan Record Quarantine</p>
              <p className="text-2xs text-slate-400">Route unmapped foreign keys to rejected_records table</p>
            </div>
            <Badge variant="success" size="sm">Active</Badge>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="flex items-center justify-end gap-3">
        {saved && (
          <span className="text-xs text-emerald-600 flex items-center gap-1 font-medium">
            <CheckCircle2 className="w-4 h-4" /> Settings updated
          </span>
        )}
        <Button size="sm" variant="primary" leftIcon={<Save className="w-3.5 h-3.5" />} onClick={handleSave}>
          Save Configuration
        </Button>
      </div>
    </motion.div>
  );
};
