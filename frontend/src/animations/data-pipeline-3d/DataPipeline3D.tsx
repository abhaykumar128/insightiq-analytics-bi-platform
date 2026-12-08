import React, { useState, useEffect, useRef } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import {
  Play,
  Pause,
  RotateCcw,
  Sparkles,
  Layers,
  ZoomIn,
  ZoomOut,
  Maximize2,
} from 'lucide-react';
import { PIPELINE_NODES, type Pipeline3DNode } from './types';
import { PipelineNode3D } from './PipelineNode3D';
import { ParticleStream } from './ParticleStream';
import { NodeDetailOverlay } from './NodeDetailOverlay';
import { Pipeline2DFallback } from './Pipeline2DFallback';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';

export interface DataPipeline3DProps {
  className?: string;
  heightClass?: string;
}

function checkWebGLSupport(): boolean {
  try {
    const canvas = document.createElement('canvas');
    return !!(window.WebGLRenderingContext && (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')));
  } catch {
    return false;
  }
}

export const DataPipeline3D: React.FC<DataPipeline3DProps> = ({
  className = '',
  heightClass = 'h-[520px]',
}) => {
  const [selectedNode, setSelectedNode] = useState<Pipeline3DNode | null>(PIPELINE_NODES[0]);
  const [isPaused, setIsPaused] = useState(false);
  const [is2DMode, setIs2DMode] = useState(false);
  const [webGLSupported, setWebGLSupported] = useState(true);

  const controlsRef = useRef<OrbitControlsImpl>(null);

  useEffect(() => {
    const supported = checkWebGLSupport();
    setWebGLSupported(supported);
    if (!supported) {
      setIs2DMode(true);
    }
  }, []);

  const handleResetCamera = () => {
    if (controlsRef.current) {
      controlsRef.current.reset();
    }
  };

  const handleZoomIn = () => {
    if (controlsRef.current) {
      const camera = controlsRef.current.object;
      camera.position.multiplyScalar(0.85);
      controlsRef.current.update();
    }
  };

  const handleZoomOut = () => {
    if (controlsRef.current) {
      const camera = controlsRef.current.object;
      camera.position.multiplyScalar(1.15);
      controlsRef.current.update();
    }
  };

  return (
    <div
      className={`relative w-full rounded-2xl overflow-hidden border border-slate-800 bg-slate-950 shadow-2xl flex flex-col ${heightClass} ${className}`}
    >
      {/* Top Floating Control Toolbar */}
      <div className="absolute top-4 left-4 right-4 z-20 flex flex-wrap items-center justify-between gap-3 pointer-events-none">
        <div className="flex items-center gap-2 pointer-events-auto bg-slate-900/80 backdrop-blur-md px-3 py-1.5 rounded-xl border border-slate-700/60 shadow-lg">
          <Sparkles className="w-4 h-4 text-blue-400" />
          <span className="text-xs font-bold text-white tracking-wide">
            Interactive 3D Pipeline
          </span>
          <Badge variant="violet" size="sm">
            {isPaused ? 'Paused' : 'Simulating Flow'}
          </Badge>
        </div>

        <div className="flex items-center gap-1.5 pointer-events-auto bg-slate-900/80 backdrop-blur-md p-1 rounded-xl border border-slate-700/60 shadow-lg">
          <button
            onClick={() => setIsPaused(!isPaused)}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
            title={isPaused ? 'Resume Animation' : 'Pause Animation'}
          >
            {isPaused ? <Play className="w-4 h-4 text-emerald-400" /> : <Pause className="w-4 h-4" />}
          </button>

          <button
            onClick={handleZoomIn}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
            title="Zoom In"
          >
            <ZoomIn className="w-4 h-4" />
          </button>

          <button
            onClick={handleZoomOut}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
            title="Zoom Out"
          >
            <ZoomOut className="w-4 h-4" />
          </button>

          <button
            onClick={handleResetCamera}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
            title="Reset Camera View"
          >
            <RotateCcw className="w-4 h-4" />
          </button>

          {webGLSupported && (
            <button
              onClick={() => setIs2DMode(!is2DMode)}
              className="px-2 py-1 rounded-lg text-2xs font-semibold text-slate-300 hover:text-white hover:bg-slate-800 transition-colors"
              title="Toggle 2D / 3D Mode"
            >
              {is2DMode ? 'Switch to 3D' : '2D Fallback'}
            </button>
          )}
        </div>
      </div>

      {/* 3D Scene or 2D Fallback */}
      {is2DMode || !webGLSupported ? (
        <Pipeline2DFallback selectedNode={selectedNode} onSelectNode={setSelectedNode} />
      ) : (
        <div className="w-full h-full relative cursor-grab active:cursor-grabbing">
          <Canvas
            camera={{ position: [0, 2.5, 17], fov: 45 }}
            gl={{ antialias: true, alpha: true }}
          >
            {/* Ambient & Controlled Point Lights */}
            <ambientLight intensity={0.5} />
            <directionalLight position={[10, 15, 10]} intensity={1.2} />
            <pointLight position={[-10, 5, 5]} intensity={1.5} color="#3b82f6" />
            <pointLight position={[10, -5, 5]} intensity={1.5} color="#8b5cf6" />
            <pointLight position={[0, 8, 8]} intensity={1.0} color="#10b981" />

            {/* Orbit Controls with bounded angles */}
            <OrbitControls
              ref={controlsRef}
              enableDamping
              dampingFactor={0.05}
              minDistance={6}
              maxDistance={30}
              maxPolarAngle={Math.PI / 1.7}
              minPolarAngle={Math.PI / 3.5}
            />

            {/* Flowing Animated Particle Stream */}
            <ParticleStream isPaused={isPaused} />

            {/* Render All 8 Architecture Nodes in 3D */}
            {PIPELINE_NODES.map((node) => (
              <PipelineNode3D
                key={node.id}
                node={node}
                isSelected={selectedNode?.id === node.id}
                onSelect={(n) => setSelectedNode(n)}
                isPaused={isPaused}
              />
            ))}
          </Canvas>
        </div>
      )}

      {/* Interactive Selected Node Overlay Drawer */}
      <NodeDetailOverlay node={selectedNode} onClose={() => setSelectedNode(null)} />
    </div>
  );
};
