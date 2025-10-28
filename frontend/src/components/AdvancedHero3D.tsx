import { Environment, Float, OrbitControls, Sparkles, Stars } from '@react-three/drei'
import { Canvas, useFrame } from '@react-three/fiber'
import React, { Suspense, useMemo, useRef, useState } from 'react'
import * as THREE from 'three'

// Loading component
function LoadingFallback() {
    return (
        <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
            <div className="text-center">
                <div className="relative">
                    <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-orange-400 mx-auto"></div>
                    <div className="absolute inset-0 animate-ping rounded-full h-16 w-16 border-2 border-orange-300 opacity-20"></div>
                </div>
                <p className="text-white mt-4 text-lg font-medium">Initializing AI Experience...</p>
            </div>
        </div>
    )
}

// Advanced floating AI brain with neural network
function AIBrain({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const brainRef = useRef<THREE.Group>(null!)
    const [hovered, setHovered] = useState(false)

    useFrame((state) => {
        if (brainRef.current) {
            // Complex rotation patterns
            brainRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.4
            brainRef.current.rotation.x = Math.cos(state.clock.elapsedTime * 0.2) * 0.2

            // Responsive mouse following with momentum
            const targetX = mousePosition.x * 2
            const targetY = mousePosition.y * 1.5

            brainRef.current.position.x = THREE.MathUtils.lerp(brainRef.current.position.x, targetX, 0.08)
            brainRef.current.position.y = THREE.MathUtils.lerp(brainRef.current.position.y, targetY, 0.08)

            // Dynamic scaling on hover
            const targetScale = hovered ? 1.4 : 1
            brainRef.current.scale.setScalar(THREE.MathUtils.lerp(brainRef.current.scale.x, targetScale, 0.1))
        }
    })

    return (
        <group ref={brainRef}>
            <Float speed={3} rotationIntensity={0.4} floatIntensity={0.6}>
                {/* Central AI Core */}
                <mesh
                    onPointerOver={() => setHovered(true)}
                    onPointerOut={() => setHovered(false)}
                >
                    <icosahedronGeometry args={[1.2, 2]} />
                    <meshStandardMaterial
                        color="#f97316"
                        metalness={0.9}
                        roughness={0.1}
                        emissive="#f97316"
                        emissiveIntensity={0.3}
                        transparent
                        opacity={0.9}
                    />
                </mesh>

                {/* Neural Network Nodes */}
                {Array.from({ length: 12 }).map((_, i) => {
                    const angle = (i / 12) * Math.PI * 2
                    const radius = 2.5
                    const x = Math.cos(angle) * radius
                    const y = Math.sin(angle) * radius
                    const z = Math.sin(i * 0.5) * 0.5

                    return (
                        <Float key={i} speed={2 + Math.random()} rotationIntensity={0.3} floatIntensity={0.4}>
                            <mesh position={[x, y, z]}>
                                <sphereGeometry args={[0.1 + Math.random() * 0.1]} />
                                <meshStandardMaterial
                                    color={i % 3 === 0 ? "#3b82f6" : i % 3 === 1 ? "#fbbf24" : "#10b981"}
                                    emissive={i % 3 === 0 ? "#3b82f6" : i % 3 === 1 ? "#fbbf24" : "#10b981"}
                                    emissiveIntensity={0.5}
                                    transparent
                                    opacity={0.8}
                                />
                            </mesh>
                        </Float>
                    )
                })}

                {/* Energy Lightning Bolts */}
                {Array.from({ length: 6 }).map((_, i) => {
                    const angle = (i / 6) * Math.PI * 2
                    const x = Math.cos(angle) * 1.8
                    const y = Math.sin(angle) * 1.8

                    return (
                        <Float key={`bolt-${i}`} speed={4} rotationIntensity={0.8} floatIntensity={1}>
                            <mesh position={[x, y, 0]} rotation={[0, 0, angle]}>
                                <cylinderGeometry args={[0.02, 0.08, 2]} />
                                <meshStandardMaterial
                                    color="#fbbf24"
                                    emissive="#fbbf24"
                                    emissiveIntensity={1}
                                    transparent
                                    opacity={0.9}
                                />
                            </mesh>
                        </Float>
                    )
                })}
            </Float>
        </group>
    )
}

// Floating documents/resumes with realistic animation
function FloatingDocuments({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const documents = [
        { pos: [-6, 3, -2], color: "#ffffff", rotation: [0.2, 0.3, 0] },
        { pos: [6, -2, -3], color: "#f3f4f6", rotation: [-0.1, -0.2, 0.1] },
        { pos: [-4, -4, 1], color: "#e5e7eb", rotation: [0.1, 0.4, -0.1] },
        { pos: [5, 4, -1], color: "#f9fafb", rotation: [-0.2, 0.1, 0.2] },
    ]

    return (
        <>
            {documents.map((doc, i) => (
                <FloatingDocument
                    key={i}
                    position={doc.pos as [number, number, number]}
                    color={doc.color}
                    rotation={doc.rotation as [number, number, number]}
                    mousePosition={mousePosition}
                />
            ))}
        </>
    )
}

function FloatingDocument({
    position,
    color,
    rotation,
    mousePosition
}: {
    position: [number, number, number],
    color: string,
    rotation: [number, number, number],
    mousePosition: { x: number; y: number }
}) {
    const meshRef = useRef<THREE.Group>(null!)

    useFrame((state) => {
        if (meshRef.current) {
            // Follow mouse with offset
            const influence = 0.3
            meshRef.current.position.x = position[0] + mousePosition.x * influence
            meshRef.current.position.y = position[1] + mousePosition.y * influence

            // Natural floating animation
            meshRef.current.position.z = position[2] + Math.sin(state.clock.elapsedTime * 0.8 + position[0]) * 0.3
            meshRef.current.rotation.y += 0.005
        }
    })

    return (
        <group ref={meshRef}>
            <Float speed={1.5} rotationIntensity={0.2} floatIntensity={0.3}>
                <mesh rotation={rotation}>
                    {/* Document body */}
                    <boxGeometry args={[1, 1.4, 0.02]} />
                    <meshStandardMaterial
                        color={color}
                        metalness={0.1}
                        roughness={0.9}
                        transparent
                        opacity={0.8}
                    />
                </mesh>

                {/* Document content lines */}
                {Array.from({ length: 8 }).map((_, i) => (
                    <mesh key={i} position={[0, 0.5 - i * 0.12, 0.02]}>
                        <boxGeometry args={[0.8, 0.02, 0.01]} />
                        <meshStandardMaterial color="#1f2937" opacity={0.6} transparent />
                    </mesh>
                ))}
            </Float>
        </group>
    )
}

// Advanced particle system
function AdvancedParticles({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const particlesRef = useRef<THREE.Points>(null!)
    const particleCount = 200

    const { positions, colors, sizes } = useMemo(() => {
        const positions = new Float32Array(particleCount * 3)
        const colors = new Float32Array(particleCount * 3)
        const sizes = new Float32Array(particleCount)

        const colorPalette = [
            new THREE.Color("#f97316"),
            new THREE.Color("#3b82f6"),
            new THREE.Color("#fbbf24"),
            new THREE.Color("#10b981"),
            new THREE.Color("#8b5cf6"),
        ]

        for (let i = 0; i < particleCount; i++) {
            // Position
            positions[i * 3] = (Math.random() - 0.5) * 25
            positions[i * 3 + 1] = (Math.random() - 0.5) * 20
            positions[i * 3 + 2] = (Math.random() - 0.5) * 15

            // Color
            const color = colorPalette[Math.floor(Math.random() * colorPalette.length)]
            colors[i * 3] = color.r
            colors[i * 3 + 1] = color.g
            colors[i * 3 + 2] = color.b

            // Size
            sizes[i] = Math.random() * 0.03 + 0.01
        }

        return { positions, colors, sizes }
    }, [])

    useFrame((state) => {
        if (particlesRef.current) {
            // Mouse influence on particle movement
            particlesRef.current.rotation.y += 0.001
            particlesRef.current.rotation.x = mousePosition.y * 0.05
            particlesRef.current.rotation.z = mousePosition.x * 0.02

            // Dynamic wave motion
            const positions = particlesRef.current.geometry.attributes.position.array as Float32Array
            for (let i = 0; i < particleCount; i++) {
                const i3 = i * 3
                positions[i3 + 1] += Math.sin(state.clock.elapsedTime * 0.5 + positions[i3] * 0.1) * 0.001
            }
            particlesRef.current.geometry.attributes.position.needsUpdate = true
        }
    })

    return (
        <points ref={particlesRef}>
            <bufferGeometry>
                <bufferAttribute
                    attach="attributes-position"
                    count={particleCount}
                    array={positions}
                    itemSize={3}
                />
                <bufferAttribute
                    attach="attributes-color"
                    count={particleCount}
                    array={colors}
                    itemSize={3}
                />
                <bufferAttribute
                    attach="attributes-size"
                    count={particleCount}
                    array={sizes}
                    itemSize={1}
                />
            </bufferGeometry>
            <pointsMaterial
                size={0.02}
                vertexColors
                transparent
                opacity={0.8}
                blending={THREE.AdditiveBlending}
                sizeAttenuation
            />
        </points>
    )
}

// Holographic grid effect
function HolographicGrid({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const gridRef = useRef<THREE.Group>(null!)

    useFrame((state) => {
        if (gridRef.current) {
            gridRef.current.rotation.y = mousePosition.x * 0.1
            gridRef.current.rotation.x = mousePosition.y * 0.05
            gridRef.current.position.z = Math.sin(state.clock.elapsedTime * 0.5) * 2
        }
    })

    return (
        <group ref={gridRef}>
            {/* Grid lines */}
            {Array.from({ length: 10 }).map((_, i) => (
                <group key={i}>
                    <mesh position={[(i - 5) * 2, 0, -8]}>
                        <boxGeometry args={[0.02, 20, 0.02]} />
                        <meshStandardMaterial
                            color="#3b82f6"
                            emissive="#3b82f6"
                            emissiveIntensity={0.2}
                            transparent
                            opacity={0.3}
                        />
                    </mesh>
                    <mesh position={[0, (i - 5) * 2, -8]} rotation={[0, 0, Math.PI / 2]}>
                        <boxGeometry args={[0.02, 20, 0.02]} />
                        <meshStandardMaterial
                            color="#3b82f6"
                            emissive="#3b82f6"
                            emissiveIntensity={0.2}
                            transparent
                            opacity={0.3}
                        />
                    </mesh>
                </group>
            ))}
        </group>
    )
}

// Main 3D Scene
function Scene({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    return (
        <>
            <Environment preset="city" />
            <Stars radius={300} depth={60} count={1000} factor={7} saturation={0} fade speed={1} />

            {/* Advanced Lighting */}
            <ambientLight intensity={0.4} />
            <directionalLight
                position={[10, 10, 5]}
                intensity={1}
                color="#f97316"
                castShadow
                shadow-mapSize={[2048, 2048]}
            />
            <pointLight
                position={[-10, -5, -5]}
                intensity={0.8}
                color="#3b82f6"
            />
            <spotLight
                position={[0, 15, 0]}
                angle={0.3}
                penumbra={1}
                intensity={1}
                color="#fbbf24"
                castShadow
            />

            {/* Main Components */}
            <AIBrain mousePosition={mousePosition} />
            <FloatingDocuments mousePosition={mousePosition} />
            <AdvancedParticles mousePosition={mousePosition} />
            <HolographicGrid mousePosition={mousePosition} />

            {/* Sparkles for extra magic */}
            <Sparkles
                count={50}
                scale={[20, 20, 20]}
                size={2}
                speed={0.4}
                opacity={0.6}
                color="#fbbf24"
            />

            {/* Subtle camera controls */}
            <OrbitControls
                enableZoom={false}
                enablePan={false}
                autoRotate
                autoRotateSpeed={0.1}
                enableDamping
                dampingFactor={0.05}
                maxPolarAngle={Math.PI / 2}
                minPolarAngle={Math.PI / 3}
            />
        </>
    )
}

export default function AdvancedHero3D() {
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 })
    const [isLoaded, setIsLoaded] = useState(false)

    const handleMouseMove = (event: React.MouseEvent<HTMLDivElement>) => {
        const rect = event.currentTarget.getBoundingClientRect()
        const x = ((event.clientX - rect.left) / rect.width) * 2 - 1
        const y = -((event.clientY - rect.top) / rect.height) * 2 + 1
        setMousePosition({ x, y })
    }

    return (
        <div
            className="absolute inset-0 w-full h-full"
            onMouseMove={handleMouseMove}
        >
            {/* Dynamic gradient background */}
            <div
                className="absolute inset-0 transition-all duration-1000"
                style={{
                    background: `radial-gradient(circle at ${50 + mousePosition.x * 20}% ${50 + mousePosition.y * 20}%, 
            rgba(249, 115, 22, 0.15) 0%, 
            rgba(59, 130, 246, 0.1) 35%, 
            rgba(15, 23, 42, 0.9) 70%)`
                }}
            />

            {/* 3D Canvas */}
            <Suspense fallback={<LoadingFallback />}>
                <Canvas
                    camera={{ position: [0, 0, 12], fov: 50 }}
                    style={{
                        width: '100%',
                        height: '100%',
                        background: 'transparent'
                    }}
                    dpr={[1, 2]}
                    shadows
                    onCreated={() => setIsLoaded(true)}
                >
                    <Scene mousePosition={mousePosition} />
                </Canvas>
            </Suspense>

            {/* Dynamic overlay gradients */}
            <div
                className="absolute inset-0 transition-opacity duration-500"
                style={{
                    background: `linear-gradient(135deg, 
            rgba(15, 23, 42, ${0.7 + Math.abs(mousePosition.x) * 0.1}) 0%, 
            rgba(15, 23, 42, 0.3) 50%, 
            rgba(15, 23, 42, ${0.7 + Math.abs(mousePosition.y) * 0.1}) 100%)`
                }}
            />
        </div>
    )
}
