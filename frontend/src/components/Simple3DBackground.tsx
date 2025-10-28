import { Canvas, useFrame } from '@react-three/fiber'
import React, { Suspense, useRef, useState, useEffect } from 'react'
import * as THREE from 'three'

// Simple floating cube
function FloatingCube({ position, color, size = 1 }: {
  position: [number, number, number]
  color: string
  size?: number
}) {
  const meshRef = useRef<THREE.Mesh>(null!)

  useFrame((state) => {
    if (meshRef.current) {
      // Gentle floating animation
      meshRef.current.position.y = position[1] + Math.sin(state.clock.elapsedTime * 0.5) * 0.3
      meshRef.current.rotation.x += 0.005
      meshRef.current.rotation.y += 0.003
    }
  })

  return (
    <mesh ref={meshRef} position={position}>
      <boxGeometry args={[size, size, size]} />
      <meshStandardMaterial
        color={color}
        metalness={0.7}
        roughness={0.3}
        transparent
        opacity={0.2}
        emissive={color}
        emissiveIntensity={0.1}
      />
    </mesh>
  )
}

// Cursor-following orb
function CursorFollower({ mousePosition }: { mousePosition: { x: number; y: number } }) {
  const meshRef = useRef<THREE.Mesh>(null!)

  useFrame((state) => {
    if (meshRef.current) {
      // Smooth cursor following
      const targetX = mousePosition.x * 3
      const targetY = mousePosition.y * 2
      
      meshRef.current.position.x = THREE.MathUtils.lerp(meshRef.current.position.x, targetX, 0.1)
      meshRef.current.position.y = THREE.MathUtils.lerp(meshRef.current.position.y, targetY, 0.1)
      meshRef.current.position.z = -5 + Math.sin(state.clock.elapsedTime * 2) * 0.5
      
      meshRef.current.rotation.x += 0.01
      meshRef.current.rotation.y += 0.008
    }
  })

  return (
    <mesh ref={meshRef} position={[0, 0, -5]}>
      <sphereGeometry args={[0.3, 16, 16]} />
      <meshStandardMaterial
        color="#f97316"
        metalness={0.8}
        roughness={0.2}
        transparent
        opacity={0.4}
        emissive="#f97316"
        emissiveIntensity={0.2}
      />
    </mesh>
  )
}

// Simple 3D scene
function Scene({ mousePosition }: { mousePosition: { x: number; y: number } }) {
  return (
    <>
      {/* Ambient lighting */}
      <ambientLight intensity={0.4} />
      <directionalLight position={[10, 10, 5]} intensity={0.6} />

      {/* Cursor follower */}
      <CursorFollower mousePosition={mousePosition} />

      {/* Background cubes */}
      <FloatingCube position={[-8, 2, -8]} color="#f97316" size={1.2} />
      <FloatingCube position={[8, -2, -6]} color="#3b82f6" size={0.8} />
      <FloatingCube position={[-6, -3, -4]} color="#8b5cf6" size={1.0} />
      <FloatingCube position={[6, 3, -7]} color="#10b981" size={0.9} />
      <FloatingCube position={[0, -4, -10]} color="#f59e0b" size={0.7} />
    </>
  )
}

function LoadingFallback() {
  return null
}

export default function Simple3DBackground() {
  const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 })

  useEffect(() => {
    const handleMouseMove = (event: MouseEvent) => {
      // Normalize mouse position to -1 to 1 range
      const x = (event.clientX / window.innerWidth) * 2 - 1
      const y = -(event.clientY / window.innerHeight) * 2 + 1
      
      setMousePosition({ x, y })
    }

    window.addEventListener('mousemove', handleMouseMove)
    return () => window.removeEventListener('mousemove', handleMouseMove)
  }, [])

  return (
    <div className="absolute inset-0 w-full h-full">
      {/* Static gradient background */}
      <div className="absolute inset-0 bg-gradient-to-b from-slate-950 to-slate-900" />
      
      {/* Minimal grid lines */}
      <div 
        className="absolute inset-0 opacity-[0.015]"
        style={{
          backgroundImage: 'linear-gradient(rgba(148, 163, 184, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(148, 163, 184, 0.1) 1px, transparent 1px)',
          backgroundSize: '100px 100px'
        }}
      />
      
      {/* Single accent line */}
      <div 
        className="absolute top-1/3 left-0 right-0 h-px bg-gradient-to-r from-transparent via-orange-500/20 to-transparent"
        style={{ animation: 'subtleShimmer 8s ease-in-out infinite' }}
      />

      {/* 3D Canvas */}
      <Canvas
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%',
          pointerEvents: 'none',
        }}
        camera={{ position: [0, 0, 10], fov: 60 }}
        dpr={[1, 2]}
      >
        <Suspense fallback={<LoadingFallback />}>
          <Scene mousePosition={mousePosition} />
        </Suspense>
      </Canvas>
    </div>
  )
}
