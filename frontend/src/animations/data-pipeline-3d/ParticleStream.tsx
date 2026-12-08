import React, { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { PIPELINE_NODES } from './types';

export interface ParticleStreamProps {
  isPaused: boolean;
}

export const ParticleStream: React.FC<ParticleStreamProps> = ({ isPaused }) => {
  // Construct a CatmullRomCurve3 connecting all pipeline nodes in sequential order
  const { curve, linePoints } = useMemo(() => {
    const points = PIPELINE_NODES.map(
      (n) => new THREE.Vector3(n.position[0], n.position[1], n.position[2])
    );
    const crCurve = new THREE.CatmullRomCurve3(points, false, 'catmullrom', 0.2);
    const sampled = crCurve.getPoints(200);
    return { curve: crCurve, linePoints: sampled };
  }, []);

  const particlesCount = 60;
  const particlesRef = useRef<THREE.InstancedMesh>(null);
  const tempObject = useMemo(() => new THREE.Object3D(), []);

  // Track progress of each particle along the curve (0.0 to 1.0)
  const particleProgress = useMemo(() => {
    const arr = new Float32Array(particlesCount);
    for (let i = 0; i < particlesCount; i++) {
      arr[i] = i / particlesCount;
    }
    return arr;
  }, [particlesCount]);

  useFrame((_, delta) => {
    if (isPaused || !particlesRef.current) return;

    const speed = 0.08; // Speed of data flow

    for (let i = 0; i < particlesCount; i++) {
      particleProgress[i] = (particleProgress[i] + delta * speed) % 1.0;
      const point = curve.getPointAt(particleProgress[i]);

      tempObject.position.set(point.x, point.y, point.z);
      tempObject.scale.setScalar(0.12);
      tempObject.updateMatrix();

      particlesRef.current.setMatrixAt(i, tempObject.matrix);
    }
    particlesRef.current.instanceMatrix.needsUpdate = true;
  });

  const lineGeometry = useMemo(() => {
    return new THREE.BufferGeometry().setFromPoints(linePoints);
  }, [linePoints]);

  return (
    <group>
      {/* Glowing Connection Path Line */}
      {/* @ts-ignore */}
      <line geometry={lineGeometry}>
        <lineBasicMaterial color="#3b82f6" transparent opacity={0.35} linewidth={1.5} />
      </line>

      {/* Instanced Data Particles Flowing Along Path */}
      <instancedMesh ref={particlesRef} args={[undefined, undefined, particlesCount]}>
        <sphereGeometry args={[0.8, 12, 12]} />
        <meshStandardMaterial
          color="#60a5fa"
          emissive="#3b82f6"
          emissiveIntensity={1.2}
          roughness={0.1}
          metalness={0.9}
        />
      </instancedMesh>
    </group>
  );
};
