import { useRef, Suspense, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Sphere, MeshDistortMaterial, Float } from '@react-three/drei'
import * as THREE from 'three'

function WebGLFallback() {
  return (
    <div className="w-full h-full flex items-center justify-center">
      <div className="relative w-64 h-64">
        <div className="absolute inset-0 bg-gradient-to-br from-primary-500 via-primary-600 to-purple-600 rounded-full animate-pulse" />
        <div className="absolute inset-4 bg-gradient-to-tr from-primary-400 via-primary-500 to-purple-500 rounded-full opacity-75 animate-pulse delay-75" />
        <div className="absolute inset-8 bg-gradient-to-bl from-primary-300 via-primary-400 to-purple-400 rounded-full opacity-50 animate-pulse delay-150" />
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
