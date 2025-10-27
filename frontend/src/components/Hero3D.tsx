import { useRef, Suspense, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Sphere, MeshDistortMaterial, Float } from '@react-three/drei'
import * as THREE from 'three'

function WebGLFallback() {
  return (
    <div className="w-full h-full bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 rounded-3xl overflow-hidden relative border border-slate-800/50">
      {/* Animated glowing orb - Orange theme */}
      <div className="absolute inset-0 flex items-center justify-center">
        <div className="relative">
          {/* Outer glow layers - Orange */}
          <div className="absolute inset-0 w-64 h-64 -translate-x-1/2 -translate-y-1/2 top-1/2 left-1/2">
            <div className="absolute inset-0 bg-gradient-to-r from-orange-500/20 via-amber-500/30 to-orange-600/20 rounded-full blur-3xl animate-pulse" />
          </div>
          <div className="absolute inset-0 w-48 h-48 -translate-x-1/2 -translate-y-1/2 top-1/2 left-1/2">
            <div className="absolute inset-0 bg-gradient-to-r from-orange-400/30 via-amber-400/40 to-orange-500/30 rounded-full blur-2xl animate-pulse" style={{ animationDelay: '0.5s' }} />
          </div>
          {/* Core bright orb - Orange */}
          <div className="absolute inset-0 w-32 h-32 -translate-x-1/2 -translate-y-1/2 top-1/2 left-1/2">
            <div className="absolute inset-0 bg-gradient-to-r from-orange-300 via-amber-200 to-orange-400 rounded-full blur-xl" />
          </div>
          {/* Brightest center */}
          <div className="absolute inset-0 w-16 h-16 -translate-x-1/2 -translate-y-1/2 top-1/2 left-1/2">
            <div className="absolute inset-0 bg-white rounded-full blur-lg" />
          </div>
        </div>
      </div>
      
      {/* Subtle grid pattern */}
      <div className="absolute inset-0 opacity-5" style={{
        backgroundImage: 'linear-gradient(rgba(255,255,255,0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.1) 1px, transparent 1px)',
        backgroundSize: '50px 50px'
      }} />
    </div>
  )
}

function AnimatedSphere() {
  const meshRef = useRef<THREE.Mesh>(null!)
  const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent)
  
  const segments = isMobile ? 32 : 64
  
  useFrame((state) => {
    const t = state.clock.getElapsedTime()
    if (meshRef.current) {
      meshRef.current.rotation.x = Math.sin(t / 4) / 8
      meshRef.current.rotation.y = Math.sin(t / 2) / 8
      meshRef.current.position.y = Math.sin(t / 1.5) / 10
    }
  })

  return (
    <Float speed={1.5} rotationIntensity={0.5} floatIntensity={0.5}>
      <Sphere ref={meshRef} args={[1, segments, segments]} scale={2.5}>
        <MeshDistortMaterial
          color="#f97316"
          attach="material"
          distort={0.3}
          speed={isMobile ? 1 : 1.5}
          roughness={0.2}
          metalness={0.8}
          emissive="#ea580c"
          emissiveIntensity={0.5}
        />
      </Sphere>
    </Float>
  )
}

function Scene() {
  return (
    <>
      <ambientLight intensity={0.5} />
      <directionalLight position={[10, 10, 5]} intensity={1} />
      <directionalLight position={[-10, -10, -5]} intensity={0.5} />
      <AnimatedSphere />
      <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.5} />
    </>
  )
}

export default function Hero3D() {
  const isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent)
  const [webglError, setWebglError] = useState(false)

  useEffect(() => {
    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl')
    if (!gl) {
      console.warn('WebGL not available, using fallback visualization')
      setWebglError(true)
    }
  }, [])

  if (webglError) {
    return <WebGLFallback />
  }

  return (
    <div className="w-full h-full bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 rounded-3xl overflow-hidden border border-slate-800/50">
      <Canvas
        camera={{ position: [0, 0, 5], fov: 45 }}
        gl={{
          powerPreference: "high-performance",
          alpha: true,
          antialias: !isMobile,
          stencil: false,
          depth: true,
        }}
        dpr={[1, isMobile ? 1 : 2]}
        performance={{ min: isMobile ? 0.5 : 0.75 }}
        onCreated={(state) => {
          if (!state.gl) {
            setWebglError(true)
          }
        }}
      >
        <Suspense fallback={null}>
          <Scene />
        </Suspense>
      </Canvas>
    </div>
  )
}
