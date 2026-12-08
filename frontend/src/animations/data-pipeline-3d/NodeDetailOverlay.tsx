import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, CheckCircle2, Clock, Database, Layers, ArrowRight } from 'lucide-react';
import type { Pipeline3DNode } from './types';
import { Badge } from '@/components/ui/Badge';
import { formatNumber } from '@/utils/formatters';

export interface NodeDetailOverlayProps {
  node: Pipeline3DNode | null;
  onClose: () => void;
}

export const NodeDetailOverlay: React.FC<NodeDetailOverlayProps> = ({ node, onClose }) => {
  return (
    <AnimatePresence>
      {node && (
        <motion.div
          initial={{ opacity: 0, y: 15, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 15, scale: 0.95 }}
          transition={{ duration: 0.15 }}
          className="absolute bottom-6 left-6 z-20 w-80 sm:w-96 rounded-xl border border-slate-700/80 bg-slate-900/95 text-slate-100 p-5 shadow-2xl backdrop-blur-xl space-y-4"
        >
          {/* Header */}
          <div className="flex items-start justify-between">
            <div>
              <div className="flex items-center gap-2">
                <span className="text-2xs font-mono font-bold text-blue-400 uppercase tracking-wider">
                  STAGE {node.order}
                </span>
                <Badge variant="success" size="sm" dot>
                  {node.status.toUpperCase()}
                </Badge>
              </div>
              <h3 className="text-base font-bold text-white mt-1">
                {node.name}
              </h3>
            </div>
            <button
              onClick={onClose}
              className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            {node.description}
          </p>

          {/* Metrics */}
          <div className="grid grid-cols-2 gap-3 p-3 rounded-lg bg-slate-950/70 border border-slate-800/80 font-mono text-2xs">
            <div>
              <span className="text-slate-400 block uppercase">Records Processed</span>
              <span className="text-sm font-bold text-emerald-400">
                {formatNumber(node.recordsProcessed)} rows
              </span>
            </div>
            <div>
              <span className="text-slate-400 block uppercase">Processing Duration</span>
              <span className="text-sm font-bold text-slate-200">
                {node.duration}
              </span>
            </div>
          </div>

          {/* Technology & Stage Details */}
          <div className="space-y-1.5 text-2xs">
            <span className="text-slate-400 font-semibold uppercase tracking-wider block">
              Associated Architecture Tech
            </span>
            <code className="text-blue-400 block bg-slate-950/80 px-2 py-1 rounded border border-slate-800 font-mono">
              {node.technology}
            </code>
          </div>

          {/* Stage Sub-steps */}
          <div className="space-y-1 text-2xs text-slate-400">
            {node.stageDetails.map((detail, idx) => (
              <div key={idx} className="flex items-center gap-1.5">
                <CheckCircle2 className="w-3 h-3 text-emerald-400 shrink-0" />
                <span>{detail}</span>
              </div>
            ))}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};
