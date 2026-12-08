import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles, Layers, Box, Cpu, Info } from 'lucide-react';
import { DataPipeline3D } from '@/animations/data-pipeline-3d';
import { Badge } from '@/components/ui/Badge';

export const Pipeline3DPage: React.FC = () => {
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
              Interactive 3D Data Pipeline Architecture
            </h2>
            <Badge variant="violet" size="sm" dot>
              Three.js + React Three Fiber
            </Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Real-time interactive 3D representation showing how data flows from raw CSV source files to the Power BI semantic layer.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Badge variant="default" size="sm">
            Drag to Rotate • Scroll to Zoom
          </Badge>
        </div>
      </div>

      {/* 3D Canvas Container */}
      <DataPipeline3D heightClass="h-[600px]" />

      {/* Architecture Explanatory Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-blue-500" />
            <h3 className="text-xs font-bold text-slate-900 dark:text-slate-100 uppercase tracking-wider">
              8-Stage Architectural Pipeline
            </h3>
          </div>
          <p className="text-2xs text-slate-500 dark:text-slate-400 leading-relaxed">
            From ingestion through extraction, cleaning, 5-pillar statistical validation, PostgreSQL star-schema warehousing, SQL aggregations, and business metrics.
          </p>
        </div>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4 text-emerald-500" />
            <h3 className="text-xs font-bold text-slate-900 dark:text-slate-100 uppercase tracking-wider">
              Instanced Particle Stream
            </h3>
          </div>
          <p className="text-2xs text-slate-500 dark:text-slate-400 leading-relaxed">
            Data packets stream along Catmull-Rom splines connecting consecutive processing engines, illustrating real-time asynchronous throughput.
          </p>
        </div>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-2">
          <div className="flex items-center gap-2">
            <Box className="w-4 h-4 text-purple-500" />
            <h3 className="text-xs font-bold text-slate-900 dark:text-slate-100 uppercase tracking-wider">
              WebGL & 2D Compatibility
            </h3>
          </div>
          <p className="text-2xs text-slate-500 dark:text-slate-400 leading-relaxed">
            Automatically detects GPU acceleration; provides an accessible high-contrast 2D architectural fallback on low-power devices.
          </p>
        </div>
      </div>
    </motion.div>
  );
};
