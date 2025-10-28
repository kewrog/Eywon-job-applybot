import { Canvas, useFrame } from '@react-three/fiber'
import React, { Suspense, useRef, useState } from 'react'
import * as THREE from 'three'

// Simple animated shapes that follow mouse
function InteractiveShape({
    position,
    color,
    size = 0.5,
    mousePosition
}: {
    position: [number, number, number],
    color: string,
    size?: number,
    mousePosition: { x: number; y: number }
}) {
    const meshRef = useRef<THREE.Mesh>(null!)

    useFrame((state) => {
        if (meshRef.current) {
            // Basic rotation
            meshRef.current.rotation.x += 0.003
            meshRef.current.rotation.y += 0.002

            // Follow mouse movement
            const targetX = position[0] + mousePosition.x * 1.5
            const targetY = position[1] + mousePosition.y * 1.5

            meshRef.current.position.x = THREE.MathUtils.lerp(meshRef.current.position.x, targetX, 0.05)
            meshRef.current.position.y = THREE.MathUtils.lerp(meshRef.current.position.y, targetY, 0.05)

            // Floating animation
            meshRef.current.position.z = position[2] + Math.sin(state.clock.elapsedTime * 0.8 + position[0]) * 0.3
        }
    })

    return (
        <mesh ref={meshRef} position={position}>
            <sphereGeometry args={[size, 16, 16]} />
            <meshStandardMaterial
                color={color}
                metalness={0.8}
                roughness={0.2}
                transparent
                opacity={0.3}
                emissive={color}
                emissiveIntensity={0.1}
            />
        </mesh>
    )
}

// Animated particles
function ParticleField({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const particlesRef = useRef<THREE.Points>(null!)

    useFrame((state) => {
        if (particlesRef.current) {
            particlesRef.current.rotation.y += 0.001
            // Subtle mouse influence on particle rotation
            particlesRef.current.rotation.x = mousePosition.y * 0.1
            particlesRef.current.rotation.z = mousePosition.x * 0.05
        }
    })

    const particles = React.useMemo(() => {
        const count = 100
        const positions = new Float32Array(count * 3)

        for (let i = 0; i < count * 3; i += 3) {
            positions[i] = (Math.random() - 0.5) * 20     // x
            positions[i + 1] = (Math.random() - 0.5) * 15 // y
            positions[i + 2] = (Math.random() - 0.5) * 10 // z
        }

        return positions
    }, [])

    return (
        <points ref={particlesRef}>
            <bufferGeometry>
                <bufferAttribute
                    attach="attributes-position"
                    count={particles.length / 3}
                    array={particles}
                    itemSize={3}
                />
            </bufferGeometry>
            <pointsMaterial
                size={0.02}
                color="#f97316"
                transparent
                opacity={0.6}
                blending={THREE.AdditiveBlending}
            />
        </points>
    )
}

// Main 3D scene
function Scene({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    return (
        <>
            <ambientLight intensity={0.3} />
            <directionalLight
                position={[10, 10, 5]}
                intensity={0.4}
                color="#f97316"
            />
            <pointLight
                position={[-5, -5, -5]}
                intensity={0.3}
                color="#3b82f6"
            />

            {/* Interactive floating shapes */}
            <InteractiveShape
                position={[-6, 2, -4]}
                color="#f97316"
                size={0.8}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[6, -1, -5]}
                color="#3b82f6"
                size={1.0}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[-4, -3, -3]}
                color="#fbbf24"
                size={0.6}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[4, 3, -6]}
                color="#8b5cf6"
                size={0.9}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[0, -4, -4]}
                color="#10b981"
                size={0.7}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[-8, 1, -3]}
                color="#f97316"
                size={0.5}
                mousePosition={mousePosition}
            />
            <InteractiveShape
                position={[8, 0, -5]}
                color="#3b82f6"
                size={0.6}
                mousePosition={mousePosition}
            />

            {/* Particle field */}
            <ParticleField mousePosition={mousePosition} />
        </>
    )
}

export default function Interactive3DBackground() {
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 })

    const handleMouseMove = (event: React.MouseEvent<HTMLDivElement>) => {
        const rect = event.currentTarget.getBoundingClientRect()
        const x = ((event.clientX - rect.left) / rect.width) * 2 - 1
        const y = -((event.clientY - rect.top) / rect.height) * 2 + 1
        setMousePosition({ x, y })
    }

    return (
        <div
            className="absolute inset-0 w-full h-full cursor-none"
            onMouseMove={handleMouseMove}
        >
            {/* Gradient background */}
            <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900" />

            {/* 3D Canvas */}
            <Suspense fallback={null}>
                <Canvas
                    camera={{ position: [0, 0, 8], fov: 60 }}
                    style={{
                        width: '100%',
                        height: '100%',
                        background: 'transparent'
                    }}
                    dpr={[1, 2]}
                >
                    <Scene mousePosition={mousePosition} />
                </Canvas>
            </Suspense>

            {/* Overlay for better text readability */}
            <div className="absolute inset-0 bg-gradient-to-r from-slate-900/40 via-slate-900/20 to-slate-900/40 pointer-events-none" />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-900/60 via-transparent to-slate-900/30 pointer-events-none" />
        </div>
    )
}
