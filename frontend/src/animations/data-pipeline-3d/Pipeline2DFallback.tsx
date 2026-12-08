import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, ArrowRight, Layers, Database, Sparkles, BarChart3 } from 'lucide-react';
import { PIPELINE_NODES, type Pipeline3DNode } from './types';
import { Badge } from '@/components/ui/Badge';

export interface Pipeline2DFallbackProps {
  selectedNode: Pipeline3DNode | null;
  onSelectNode: (node: Pipeline3DNode) => void;
}

export const Pipeline2DFallback: React.FC<Pipeline2DFallbackProps> = ({
  selectedNode,
  onSelectNode,
}) => {
  return (
    <div className="w-full h-full p-6 flex flex-col justify-between overflow-y-auto bg-slate-900 text-slate-100 rounded-xl border border-slate-800">
      <div className="flex items-center justify-between pb-4 border-b border-slate-800">
        <div>
          <span className="text-2xs font-semibold text-blue-400 uppercase tracking-wider">
            2D Architecture View (WebGL Fallback Mode)
          </span>
          <h3 className="text-base font-bold text-white mt-0.5">
            End-to-End Analytics & Data Pipeline
          </h3>
        </div>
        <Badge variant="info" size="sm">2D Vector Mode</Badge>
      </div>

      {/* Grid of Nodes */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 my-6">
        {PIPELINE_NODES.map((node) => {
          const isSelected = selectedNode?.id === node.id;
          return (
            <div
              key={node.id}
              onClick={() => onSelectNode(node)}
              className={`p-4 rounded-xl border transition-all cursor-pointer ${
                isSelected
                  ? 'border-blue-500 bg-blue-950/40 ring-2 ring-blue-500/30'
                  : 'border-slate-800 bg-slate-950/60 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <span className="text-2xs font-mono text-slate-400">STAGE {node.order}</span>
                <span className="w-2 h-2 rounded-full bg-emerald-500" />
              </div>
              <h4 className="text-sm font-bold text-white">{node.name}</h4>
              <p className="text-2xs text-slate-400 mt-1 line-clamp-2">{node.description}</p>
              <div className="mt-3 pt-2 border-t border-slate-900 flex justify-between text-2xs font-mono text-slate-400">
                <span>{node.duration}</span>
                <span className="text-emerald-400 font-semibold">{node.recordsProcessed.toLocaleString()} rows</span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="p-3 rounded-lg bg-slate-950/80 border border-slate-800 text-2xs text-slate-400 flex items-center justify-between">
        <span>Click on any architecture node to inspect stage parameters and telemetry metadata.</span>
        <span className="text-emerald-400 font-medium">Pipeline Status: Operational</span>
      </div>
    </div>
  );
};
