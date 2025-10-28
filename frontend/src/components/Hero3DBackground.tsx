import { Environment, Float } from '@react-three/drei'
import { Canvas, useFrame } from '@react-three/fiber'
import { Suspense, useRef, useState } from 'react'
import * as THREE from 'three'

function LoadingFallback() {
    return (
        <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
            <div className="text-white text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-400 mx-auto mb-3"></div>
                <p className="text-sm opacity-75">Loading...</p>
            </div>
        </div>
    )
}

function ErrorFallback() {
    return (
        <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900" />
    )
}

// Simple floating shapes
function FloatingShape({ position, color, size = 0.5 }: {
    position: [number, number, number],
    color: string,
    size?: number
}) {
    const meshRef = useRef<THREE.Mesh>(null!)

    useFrame((state) => {
        if (meshRef.current) {
            meshRef.current.rotation.x += 0.004
            meshRef.current.rotation.y += 0.002
            meshRef.current.position.y += Math.sin(state.clock.elapsedTime * 0.5 + position[0]) * 0.001
        }
    })

    return (
        <Float speed={0.5} rotationIntensity={0.1} floatIntensity={0.2}>
            <mesh ref={meshRef} position={position}>
                <sphereGeometry args={[size, 12, 12]} />
                <meshStandardMaterial
                    color={color}
                    metalness={0.7}
                    roughness={0.3}
                    transparent
                    opacity={0.12}
                    emissive={color}
                    emissiveIntensity={0.03}
                />
            </mesh>
        </Float>
    )
}

// Main 3D scene
function Scene() {
    return (
        <>
            <Environment preset="city" />
            <ambientLight intensity={0.2} />
            <directionalLight
                position={[10, 10, 5]}
                intensity={0.3}
                color="#f97316"
            />
            <pointLight
                position={[-10, -5, -5]}
                intensity={0.2}
                color="#3b82f6"
            />

            {/* Simple floating shapes */}
            <FloatingShape position={[-6, 2, -3]} color="#f97316" size={0.6} />
            <FloatingShape position={[6, -1, -4]} color="#3b82f6" size={0.8} />
            <FloatingShape position={[-4, -3, -2]} color="#fbbf24" size={0.4} />
            <FloatingShape position={[4, 3, -5]} color="#8b5cf6" size={0.7} />
            <FloatingShape position={[0, -4, -6]} color="#10b981" size={0.5} />
            <FloatingShape position={[-8, 0, -3]} color="#f97316" size={0.3} />
            <FloatingShape position={[8, 1, -4]} color="#3b82f6" size={0.5} />
        </>
    )
}

export default function Hero3DBackground() {
    const [hasError, setHasError] = useState(false)

    if (hasError) {
        return <ErrorFallback />
    }

    return (
        <div className="absolute inset-0 w-full h-full">
            {/* Gradient background */}
            <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900" />

            {/* 3D Canvas */}
            <Suspense fallback={<LoadingFallback />}>
                <Canvas
                    camera={{ position: [0, 0, 10], fov: 60 }}
                    style={{
                        width: '100%',
                        height: '100%',
                        background: 'transparent'
                    }}
                    onCreated={() => console.log('3D Canvas loaded')}
                    onError={(error) => {
                        console.error('Canvas error:', error)
                        setHasError(true)
                    }}
                >
                    <Scene />
                </Canvas>
            </Suspense>

            {/* Overlay for text readability */}
            <div className="absolute inset-0 bg-gradient-to-r from-slate-900/50 via-slate-900/20 to-slate-900/50 pointer-events-none" />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 via-transparent to-slate-900/30 pointer-events-none" />
        </div>
    )
}
