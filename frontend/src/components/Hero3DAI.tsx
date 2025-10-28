import { Environment, Float, OrbitControls } from '@react-three/drei'
import { Canvas, useFrame } from '@react-three/fiber'
import React, { Suspense, useRef, useState } from 'react'
import * as THREE from 'three'

function LoadingFallback() {
    return (
        <div className="w-full h-full bg-gradient-to-br from-orange-500/10 to-amber-500/10 rounded-2xl flex items-center justify-center">
            <div className="text-white text-center">
                <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-orange-400 mx-auto mb-4"></div>
                <p className="text-sm opacity-75">Loading AI Animation...</p>
            </div>
        </div>
    )
}

function ErrorFallback() {
    return (
        <div className="w-full h-full bg-gradient-to-br from-orange-500/10 to-amber-500/10 rounded-2xl flex items-center justify-center">
            <div className="text-center text-white">
                <div className="text-6xl mb-4">🤖</div>
                <p className="text-lg font-medium">AI-Powered Automation</p>
                <p className="text-sm opacity-75">Intelligent Job Matching</p>
            </div>
        </div>
    )
}

function FloatingDocument({ position, rotation, color }: { position: [number, number, number], rotation: [number, number, number], color: string }) {
    const meshRef = useRef<THREE.Mesh>(null!)

    useFrame((state) => {
        if (meshRef.current) {
            meshRef.current.rotation.y += 0.01
            meshRef.current.position.y += Math.sin(state.clock.elapsedTime + position[0]) * 0.002
        }
    })

    return (
        <Float speed={1.5} rotationIntensity={0.3} floatIntensity={0.3}>
            <mesh ref={meshRef} position={position} rotation={rotation}>
                <boxGeometry args={[0.8, 1, 0.05]} />
                <meshStandardMaterial
                    color={color}
                    metalness={0.1}
                    roughness={0.8}
                    transparent
                    opacity={0.9}
                />
                {/* Document lines */}
                <mesh position={[0, 0.2, 0.03]}>
                    <boxGeometry args={[0.6, 0.05, 0.01]} />
                    <meshStandardMaterial color="#1f2937" />
                </mesh>
                <mesh position={[0, 0.1, 0.03]}>
                    <boxGeometry args={[0.6, 0.05, 0.01]} />
                    <meshStandardMaterial color="#1f2937" />
                </mesh>
                <mesh position={[0, 0, 0.03]}>
                    <boxGeometry args={[0.6, 0.05, 0.01]} />
                    <meshStandardMaterial color="#1f2937" />
                </mesh>
            </mesh>
        </Float>
    )
}

function AIBrain({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const brainRef = useRef<THREE.Group>(null!)
    const [hovered, setHovered] = useState(false)

    useFrame((state) => {
        if (brainRef.current) {
            // Gentle rotation
            brainRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.5) * 0.3
            brainRef.current.rotation.x = Math.cos(state.clock.elapsedTime * 0.3) * 0.1

            // Follow mouse subtly
            brainRef.current.position.x = THREE.MathUtils.lerp(brainRef.current.position.x, mousePosition.x * 0.5, 0.1)
            brainRef.current.position.y = THREE.MathUtils.lerp(brainRef.current.position.y, mousePosition.y * 0.3, 0.1)

            // Scale on hover
            const targetScale = hovered ? 1.1 : 1
            brainRef.current.scale.setScalar(THREE.MathUtils.lerp(brainRef.current.scale.x, targetScale, 0.1))
        }
    })

    return (
        <group ref={brainRef}>
            <Float speed={2} rotationIntensity={0.2} floatIntensity={0.4}>
                {/* Main AI Core */}
                <mesh
                    position={[0, 0, 0]}
                    onPointerOver={() => setHovered(true)}
                    onPointerOut={() => setHovered(false)}
                >
                    <icosahedronGeometry args={[1, 1]} />
                    <meshStandardMaterial
                        color="#f97316"
                        metalness={0.8}
                        roughness={0.2}
                        emissive="#f97316"
                        emissiveIntensity={0.1}
                    />
                </mesh>

                {/* Neural Network Connections */}
                {Array.from({ length: 8 }).map((_, i) => {
                    const angle = (i / 8) * Math.PI * 2
                    const radius = 2
                    return (
                        <mesh key={i} position={[Math.cos(angle) * radius, Math.sin(angle) * radius, 0]}>
                            <sphereGeometry args={[0.15]} />
                            <meshStandardMaterial
                                color="#3b82f6"
                                emissive="#3b82f6"
                                emissiveIntensity={0.3}
                                transparent
                                opacity={0.8}
                            />
                        </mesh>
                    )
                })}

                {/* Lightning Effects */}
                <mesh position={[1.5, 1, 0.5]} rotation={[0, 0, Math.PI / 4]}>
                    <cylinderGeometry args={[0.02, 0.08, 1.5]} />
                    <meshStandardMaterial
                        color="#fbbf24"
                        emissive="#fbbf24"
                        emissiveIntensity={0.8}
                        transparent
                        opacity={0.9}
                    />
                </mesh>
                <mesh position={[-1.2, -0.8, -0.3]} rotation={[0, 0, -Math.PI / 3]}>
                    <cylinderGeometry args={[0.02, 0.08, 1.2]} />
                    <meshStandardMaterial
                        color="#fbbf24"
                        emissive="#fbbf24"
                        emissiveIntensity={0.8}
                        transparent
                        opacity={0.9}
                    />
                </mesh>
            </Float>
        </group>
    )
}

function AutomationParticles() {
    return (
        <>
            {/* Floating resumes/documents */}
            <FloatingDocument position={[-3, 2, -2]} rotation={[0.2, 0.3, 0]} color="#ffffff" />
            <FloatingDocument position={[3, -1, -1]} rotation={[-0.1, -0.2, 0.1]} color="#f3f4f6" />
            <FloatingDocument position={[-2, -2, 1]} rotation={[0.1, 0.4, -0.1]} color="#e5e7eb" />

            {/* Data particles */}
            {Array.from({ length: 20 }).map((_, i) => (
                <Float key={i} speed={1 + Math.random()} rotationIntensity={0.5} floatIntensity={0.8}>
                    <mesh
                        position={[
                            (Math.random() - 0.5) * 8,
                            (Math.random() - 0.5) * 6,
                            (Math.random() - 0.5) * 4
                        ]}
                    >
                        <sphereGeometry args={[0.03 + Math.random() * 0.05]} />
                        <meshStandardMaterial
                            color={Math.random() > 0.5 ? "#f97316" : "#3b82f6"}
                            emissive={Math.random() > 0.5 ? "#f97316" : "#3b82f6"}
                            emissiveIntensity={0.4}
                            transparent
                            opacity={0.8}
                        />
                    </mesh>
                </Float>
            ))}
        </>
    )
}

function Scene({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    return (
        <>
            <Environment preset="city" />
            <ambientLight intensity={0.4} />
            <pointLight position={[10, 10, 10]} intensity={1} color="#f97316" />
            <pointLight position={[-10, -10, -10]} color="#3b82f6" intensity={0.8} />
            <spotLight
                position={[0, 10, 5]}
                angle={0.4}
                penumbra={1}
                intensity={0.8}
                color="#fbbf24"
            />

            <AIBrain mousePosition={mousePosition} />
            <AutomationParticles />

            <OrbitControls
                enableZoom={false}
                enablePan={false}
                autoRotate
                autoRotateSpeed={0.2}
                enableDamping
                dampingFactor={0.05}
                maxPolarAngle={Math.PI / 2}
                minPolarAngle={Math.PI / 3}
            />
        </>
    )
}

export default function Hero3DAI() {
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 })
    const [hasError, setHasError] = useState(false)

    const handleMouseMove = (event: React.MouseEvent<HTMLDivElement>) => {
        const rect = event.currentTarget.getBoundingClientRect()
        const x = ((event.clientX - rect.left) / rect.width) * 2 - 1
        const y = -((event.clientY - rect.top) / rect.height) * 2 + 1
        setMousePosition({ x, y })
    }

    if (hasError) {
        return <ErrorFallback />
    }

    return (
        <div
            className="w-full h-full relative cursor-pointer rounded-2xl overflow-hidden bg-gradient-to-br from-slate-900/50 to-slate-800/50 backdrop-blur-sm border border-slate-700/50"
            onMouseMove={handleMouseMove}
        >
            <Suspense fallback={<LoadingFallback />}>
                <Canvas
                    camera={{ position: [0, 0, 8], fov: 45 }}
                    style={{
                        width: '100%',
                        height: '100%',
                        background: 'transparent'
                    }}
                    dpr={[1, 2]}
                    onCreated={() => console.log('AI Canvas created successfully')}
                    onError={(error) => {
                        console.error('AI Canvas error:', error)
                        setHasError(true)
                    }}
                >
                    <Scene mousePosition={mousePosition} />
                </Canvas>
            </Suspense>

            {/* Subtle overlay gradient */}
            <div className="absolute inset-0 bg-gradient-to-t from-slate-900/20 via-transparent to-transparent pointer-events-none" />
        </div>
    )
}
