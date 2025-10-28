import {
    ArrowRightIcon,
    BoltIcon,
    CheckCircleIcon,
    SparklesIcon,
} from '@heroicons/react/24/outline'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import Interactive3DBackground from '../components/Interactive3DBackground'

export default function SimpleLanding() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
            {/* Header */}
            <header className="w-full border-b border-slate-800/50 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
                    <Link to="/" className="flex items-center gap-2">
                        <div className="h-9 w-9 bg-gradient-to-br from-orange-600 to-orange-500 rounded-xl flex items-center justify-center shadow-lg shadow-orange-500/25">
                            <BoltIcon className="w-6 h-6 text-white" strokeWidth={2.5} />
                        </div>
                        <span className="font-bold text-xl bg-gradient-to-r from-orange-400 to-orange-500 bg-clip-text text-transparent">
                            JobPilot AI
                        </span>
                    </Link>
                    <div className="flex items-center gap-3">
                        <Link
                            to="/login"
                            className="hidden sm:inline text-sm font-medium text-slate-300 hover:text-white transition"
                        >
                            Sign in
                        </Link>
                        <Link
                            to="/register"
                            className="bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-semibold px-6 py-2 rounded-lg text-sm flex items-center gap-2"
                        >
                            Get started free
                            <ArrowRightIcon className="w-4 h-4" />
                        </Link>
                    </div>
                </div>
            </header>

            {/* Hero Section */}
            <section className="relative overflow-hidden min-h-screen flex items-center">
                {/* Interactive 3D Background */}
                <Interactive3DBackground />

                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 w-full relative z-10">{/* ...existing content... */}
                    <div className="text-center max-w-5xl mx-auto">

                        {/* Badge */}
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.6 }}
                            className="inline-flex items-center gap-2 px-6 py-3 bg-orange-500/10 border border-orange-500/20 text-orange-300 rounded-full text-sm font-medium mb-8 backdrop-blur-lg"
                        >
                            <SparklesIcon className="w-5 h-5" />
                            AI-Powered Job Search Automation
                        </motion.div>

                        {/* Main Headline */}
                        <motion.h1
                            initial={{ opacity: 0, y: 30 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8, delay: 0.1 }}
                            className="text-5xl sm:text-6xl lg:text-7xl xl:text-8xl font-extrabold tracking-tight text-white mb-8 leading-[0.9]"
                        >
                            Land your next job{' '}
                            <span className="bg-gradient-to-r from-orange-400 via-amber-400 to-orange-500 bg-clip-text text-transparent">
                                10x faster
                            </span>{' '}
                            with AI
                        </motion.h1>

                        {/* Subtitle */}
                        <motion.p
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8, delay: 0.2 }}
                            className="text-xl sm:text-2xl text-slate-300 mb-12 leading-relaxed max-w-4xl mx-auto"
                        >
                            Stop wasting hours on job applications. JobPilot AI finds perfect matches, tailors your resume, and auto-applies to hundreds of jobs—so you can focus on landing interviews, not filling forms.
                        </motion.p>

                        {/* CTA Buttons */}
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8, delay: 0.3 }}
                            className="flex flex-col sm:flex-row gap-4 justify-center items-center mb-12"
                        >
                            <Link
                                to="/register"
                                className="group bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-semibold px-8 py-4 rounded-xl text-lg shadow-2xl shadow-orange-500/25 transform hover:scale-105 transition-all duration-200 flex items-center gap-3"
                            >
                                Start free trial
                                <ArrowRightIcon className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-200" />
                            </Link>
                            <a
                                href="#features"
                                className="group border-2 border-slate-500/50 hover:border-slate-400 text-slate-300 hover:text-white px-8 py-4 rounded-xl text-lg backdrop-blur-lg bg-slate-800/20 hover:bg-slate-700/30 transition-all duration-200 flex items-center gap-3"
                            >
                                See how it works
                            </a>
                        </motion.div>

                        {/* Trust Indicators */}
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8, delay: 0.4 }}
                            className="grid grid-cols-1 sm:grid-cols-3 gap-4 max-w-2xl mx-auto mb-12"
                        >
                            <div className="flex items-center justify-center gap-2 text-sm text-slate-400 bg-slate-800/30 px-4 py-3 rounded-lg border border-slate-700/30 backdrop-blur-lg">
                                <CheckCircleIcon className="w-5 h-5 text-green-400 flex-shrink-0" />
                                No credit card required
                            </div>
                            <div className="flex items-center justify-center gap-2 text-sm text-slate-400 bg-slate-800/30 px-4 py-3 rounded-lg border border-slate-700/30 backdrop-blur-lg">
                                <CheckCircleIcon className="w-5 h-5 text-green-400 flex-shrink-0" />
                                50 free applications
                            </div>
                            <div className="flex items-center justify-center gap-2 text-sm text-slate-400 bg-slate-800/30 px-4 py-3 rounded-lg border border-slate-700/30 backdrop-blur-lg">
                                <CheckCircleIcon className="w-5 h-5 text-green-400 flex-shrink-0" />
                                Cancel anytime
                            </div>
                        </motion.div>

                        {/* Stats */}
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.8, delay: 0.5 }}
                            className="grid grid-cols-2 lg:grid-cols-4 gap-8 max-w-3xl mx-auto"
                        >
                            <div className="text-center">
                                <div className="text-3xl lg:text-4xl font-bold bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent mb-2">
                                    10x
                                </div>
                                <div className="text-sm text-slate-400">Faster Applications</div>
                            </div>
                            <div className="text-center">
                                <div className="text-3xl lg:text-4xl font-bold bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent mb-2">
                                    95%
                                </div>
                                <div className="text-sm text-slate-400">Success Rate</div>
                            </div>
                            <div className="text-center">
                                <div className="text-3xl lg:text-4xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent mb-2">
                                    50K+
                                </div>
                                <div className="text-sm text-slate-400">Jobs Applied</div>
                            </div>
                            <div className="text-center">
                                <div className="text-3xl lg:text-4xl font-bold bg-gradient-to-r from-green-400 to-emerald-400 bg-clip-text text-transparent mb-2">
                                    24/7
                                </div>
                                <div className="text-sm text-slate-400">AI Automation</div>
                            </div>
                        </motion.div>

                    </div>
                </div>
            </section>
        </div>
    )
}
