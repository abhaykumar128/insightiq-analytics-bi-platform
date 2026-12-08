import React, { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import * as THREE from 'three';
import { PIPELINE_NODES, STATUS_COLORS, type Pipeline3DNode } from './types';

export interface PipelineNode3DProps {
  node: Pipeline3DNode;
  isSelected: boolean;
  onSelect: (node: Pipeline3DNode) => void;
  isPaused: boolean;
}

export const PipelineNode3D: React.FC<PipelineNode3DProps> = ({
  node,
  isSelected,
  onSelect,
  isPaused,
}) => {
  const meshRef = useRef<THREE.Mesh>(null);
  const ringRef = useRef<THREE.Mesh>(null);
  const [hovered, setHovered] = useState(false);

  const statusColor = STATUS_COLORS[node.status];

  useFrame((state, delta) => {
    if (isPaused) return;
    if (meshRef.current) {
      // Gentle floating animation
      meshRef.current.rotation.y += delta * 0.4;
      meshRef.current.position.y = node.position[1] + Math.sin(state.clock.elapsedTime * 1.5 + node.order) * 0.12;
    }
    if (ringRef.current) {
      ringRef.current.rotation.z -= delta * 0.8;
      ringRef.current.rotation.x += delta * 0.3;
    }
  });

  return (
    <group position={[node.position[0], node.position[1], node.position[2]]}>
      {/* Central Node Mesh */}
      <mesh
        ref={meshRef}
        onClick={(e) => {
          e.stopPropagation();
          onSelect(node);
        }}
        onPointerOver={(e) => {
          e.stopPropagation();
          setHovered(true);
        }}
        onPointerOut={() => setHovered(false)}
        scale={isSelected ? 1.35 : hovered ? 1.2 : 1.0}
      >
        <octahedronGeometry args={[0.7, 1]} />
        <meshStandardMaterial
          color={statusColor}
          emissive={statusColor}
          emissiveIntensity={isSelected ? 0.9 : hovered ? 0.6 : 0.35}
          roughness={0.2}
          metalness={0.8}
          wireframe={false}
        />
      </mesh>

      {/* Pulsing Orbiting Halo Ring */}
      <mesh ref={ringRef} scale={isSelected ? 1.6 : 1.3}>
        <torusGeometry args={[0.9, 0.02, 16, 64]} />
        <meshStandardMaterial
          color={statusColor}
          emissive={statusColor}
          emissiveIntensity={0.5}
          transparent
          opacity={0.6}
        />
      </mesh>

      {/* Floating 2D HTML Label in 3D Space */}
      <Html position={[0, -1.2, 0]} center distanceFactor={14}>
        <div
          onClick={() => onSelect(node)}
          className={`px-2.5 py-1 rounded-md text-2xs font-semibold whitespace-nowrap cursor-pointer transition-all duration-200 select-none shadow-lg ${
            isSelected
              ? 'bg-blue-600 text-white ring-2 ring-blue-400 scale-110'
              : hovered
              ? 'bg-slate-800 text-blue-400 border border-blue-500/50'
              : 'bg-slate-900/85 text-slate-200 border border-slate-700/60 backdrop-blur-sm'
          }`}
        >
          {node.name}
        </div>
      </Html>
    </group>
  );
};
