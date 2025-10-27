import { useRef, Suspense, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Sphere, MeshDistortMaterial, Float } from '@react-three/drei'
import * as THREE from 'three'

function WebGLFallback() {
  return (
    <div className="w-full h-full flex items-center justify-center">
      <div className="relative w-80 h-80">
        <div className="absolute inset-0 bg-gradient-to-br from-blue-400 via-indigo-500 to-purple-600 rounded-full opacity-90 blur-2xl animate-spin-slow" />
        <div className="absolute inset-8 bg-gradient-to-tr from-indigo-400 via-blue-500 to-purple-500 rounded-full opacity-80 blur-xl" style={{ animation: 'spin 20s linear infinite reverse' }} />
        <div className="absolute inset-16 bg-gradient-to-bl from-blue-300 via-indigo-400 to-purple-400 rounded-full opacity-70 blur-lg animate-spin-slower" />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-32 h-32 bg-white rounded-full shadow-2xl flex items-center justify-center">
            <svg className="w-20 h-20 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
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
          color="#4F46E5"
          attach="material"
          distort={0.3}
          speed={isMobile ? 1 : 1.5}
          roughness={0.2}
          metalness={0.8}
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
    <div className="w-full h-full">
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
