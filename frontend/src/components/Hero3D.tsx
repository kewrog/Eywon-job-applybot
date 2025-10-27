import { useRef, Suspense, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Sphere, MeshDistortMaterial, Float } from '@react-three/drei'
import * as THREE from 'three'

function WebGLFallback() {
  return (
    <div className="w-full h-full bg-gradient-to-br from-orange-600 via-orange-500 to-orange-600 rounded-3xl overflow-hidden relative border border-orange-700/30">
      {/* Animated glowing orb - Bottom left positioned */}
      <div className="absolute bottom-1/4 left-1/4">
        <div className="relative">
          {/* Outer glow layers - Orange */}
          <div className="absolute -inset-32">
            <div className="absolute inset-0 bg-gradient-to-r from-yellow-300/40 via-white/50 to-yellow-300/40 rounded-full blur-3xl animate-pulse" />
          </div>
          <div className="absolute -inset-24">
            <div className="absolute inset-0 bg-gradient-to-r from-yellow-200/50 via-white/60 to-yellow-200/50 rounded-full blur-2xl animate-pulse" style={{ animationDelay: '0.5s' }} />
          </div>
          {/* Core bright orb */}
          <div className="absolute -inset-16">
            <div className="absolute inset-0 bg-gradient-to-r from-yellow-100 via-white to-yellow-100 rounded-full blur-xl" />
          </div>
          {/* Brightest center */}
          <div className="absolute -inset-8">
            <div className="absolute inset-0 bg-white rounded-full blur-lg" />
          </div>
          <div className="absolute -inset-4">
            <div className="absolute inset-0 bg-white rounded-full" />
          </div>
        </div>
      </div>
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
    <div className="w-full h-full bg-gradient-to-br from-orange-600 via-orange-500 to-orange-600 rounded-3xl overflow-hidden border border-orange-700/30">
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
