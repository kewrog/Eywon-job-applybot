import { Environment, Float } from '@react-three/drei'
import { Canvas, useFrame } from '@react-three/fiber'
import React, { Suspense, useRef, useState } from 'react'
import * as THREE from 'three'

function LoadingFallback() {
    return (
        <div className="absolute inset-0 bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900" />
    )
}

// Clean geometric shapes that follow cursor elegantly
function FloatingOrb({
    position,
    size,
    color,
    mousePosition,
    speed = 1
}: {
    position: [number, number, number],
    size: number,
    color: string,
    mousePosition: { x: number; y: number },
    speed?: number
}) {
    const meshRef = useRef<THREE.Mesh>(null!)

    useFrame((state) => {
        if (meshRef.current) {
            // Elegant cursor following
            const targetX = position[0] + mousePosition.x * (speed * 0.8)
            const targetY = position[1] + mousePosition.y * (speed * 0.6)

            meshRef.current.position.x = THREE.MathUtils.lerp(meshRef.current.position.x, targetX, 0.06)
            meshRef.current.position.y = THREE.MathUtils.lerp(meshRef.current.position.y, targetY, 0.06)

            // Subtle floating animation
            meshRef.current.position.z = position[2] + Math.sin(state.clock.elapsedTime * 0.5 + position[0]) * 0.2

            // Gentle rotation
            meshRef.current.rotation.x += 0.002
            meshRef.current.rotation.y += 0.003
        }
    })

    return (
        <Float speed={0.8} rotationIntensity={0.1} floatIntensity={0.3}>
            <mesh ref={meshRef} position={position}>
                <sphereGeometry args={[size, 32, 32]} />
                <meshStandardMaterial
                    color={color}
                    metalness={0.9}
                    roughness={0.1}
                    transparent
                    opacity={0.25}
                    emissive={color}
                    emissiveIntensity={0.1}
                />
            </mesh>
        </Float>
    )
}

// Elegant wave effect that responds to cursor
function WaveField({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const waveRef = useRef<THREE.Points>(null!)

    const points = React.useMemo(() => {
        const count = 80
        const positions = new Float32Array(count * 3)

        for (let i = 0; i < count; i++) {
            const x = (i % 10 - 4.5) * 2
            const z = (Math.floor(i / 10) - 4) * 2
            const y = 0

            positions[i * 3] = x
            positions[i * 3 + 1] = y
            positions[i * 3 + 2] = z
        }

        return positions
    }, [])

    useFrame((state) => {
        if (waveRef.current) {
            const positions = waveRef.current.geometry.attributes.position.array as Float32Array

            for (let i = 0; i < 80; i++) {
                const x = positions[i * 3]
                const z = positions[i * 3 + 2]

                // Create elegant wave based on cursor position and time
                const distance = Math.sqrt(
                    Math.pow(x - mousePosition.x * 5, 2) +
                    Math.pow(z - mousePosition.y * 3, 2)
                )

                positions[i * 3 + 1] = Math.sin(distance * 0.3 - state.clock.elapsedTime * 0.8) * 0.5
            }

            waveRef.current.geometry.attributes.position.needsUpdate = true
        }
    })

    return (
        <points ref={waveRef}>
            <bufferGeometry>
                <bufferAttribute
                    attach="attributes-position"
                    count={80}
                    array={points}
                    itemSize={3}
                />
            </bufferGeometry>
            <pointsMaterial
                size={0.05}
                color="#3b82f6"
                transparent
                opacity={0.6}
                blending={THREE.AdditiveBlending}
            />
        </points>
    )
}

// Main cursor-following element
function CentralElement({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    const groupRef = useRef<THREE.Group>(null!)
    const [hovered, setHovered] = useState(false)

    useFrame((state) => {
        if (groupRef.current) {
            // Smooth cursor following
            groupRef.current.position.x = THREE.MathUtils.lerp(
                groupRef.current.position.x,
                mousePosition.x * 1.2,
                0.08
            )
            groupRef.current.position.y = THREE.MathUtils.lerp(
                groupRef.current.position.y,
                mousePosition.y * 0.8,
                0.08
            )

            // Elegant rotation
            groupRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.2

            // Scale based on hover
            const targetScale = hovered ? 1.2 : 1
            groupRef.current.scale.setScalar(
                THREE.MathUtils.lerp(groupRef.current.scale.x, targetScale, 0.1)
            )
        }
    })

    return (
        <group ref={groupRef}>
            <Float speed={2} rotationIntensity={0.2} floatIntensity={0.4}>
                <mesh
                    onPointerOver={() => setHovered(true)}
                    onPointerOut={() => setHovered(false)}
                >
                    <octahedronGeometry args={[0.8, 0]} />
                    <meshStandardMaterial
                        color="#f97316"
                        metalness={0.8}
                        roughness={0.2}
                        emissive="#f97316"
                        emissiveIntensity={0.2}
                        transparent
                        opacity={0.9}
                    />
                </mesh>
            </Float>
        </group>
    )
}

// Scene composition
function Scene({ mousePosition }: { mousePosition: { x: number; y: number } }) {
    return (
        <>
            <Environment preset="city" />

            {/* Professional lighting setup */}
            <ambientLight intensity={0.3} />
            <directionalLight
                position={[10, 10, 5]}
                intensity={0.5}
                color="#f97316"
            />
            <pointLight
                position={[-8, -8, -5]}
                intensity={0.3}
                color="#3b82f6"
            />

            {/* Central interactive element */}
            <CentralElement mousePosition={mousePosition} />

            {/* Clean floating orbs */}
            <FloatingOrb
                position={[-5, 2, -3]}
                size={0.4}
                color="#3b82f6"
                mousePosition={mousePosition}
                speed={0.8}
            />
            <FloatingOrb
                position={[5, -1, -4]}
                size={0.6}
                color="#f97316"
                mousePosition={mousePosition}
                speed={1.2}
            />
            <FloatingOrb
                position={[-3, -3, -2]}
                size={0.3}
                color="#10b981"
                mousePosition={mousePosition}
                speed={0.6}
            />
            <FloatingOrb
                position={[4, 3, -5]}
                size={0.5}
                color="#8b5cf6"
                mousePosition={mousePosition}
                speed={1.0}
            />

            {/* Elegant wave field */}
            <WaveField mousePosition={mousePosition} />
        </>
    )
}

export default function ProfessionalHero3D() {
    const [mousePosition, setMousePosition] = useState({ x: 0, y: 0 })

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
            {/* Clean gradient background */}
            <div
                className="absolute inset-0 transition-all duration-700 ease-out"
                style={{
                    background: `radial-gradient(circle at ${50 + mousePosition.x * 15}% ${50 + mousePosition.y * 15}%, 
            rgba(59, 130, 246, 0.08) 0%, 
            rgba(249, 115, 22, 0.06) 40%, 
            rgba(15, 23, 42, 0.95) 100%)`
                }}
            />

            {/* 3D Canvas */}
            <Suspense fallback={<LoadingFallback />}>
                <Canvas
                    camera={{ position: [0, 0, 10], fov: 50 }}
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

            {/* Subtle overlay for text readability */}
            <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-slate-900/40 pointer-events-none" />
        </div>
    )
}
