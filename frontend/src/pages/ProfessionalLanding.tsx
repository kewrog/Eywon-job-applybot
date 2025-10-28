import {
    ArrowRightIcon,
    BoltIcon,
    ChartBarIcon,
    CheckCircleIcon,
    ClockIcon,
    CpuChipIcon,
    RocketLaunchIcon,
    ShieldCheckIcon,
    SparklesIcon,
    UserGroupIcon
} from '@heroicons/react/24/outline'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'

// CSS animations for background
const backgroundAnimations = `
  @keyframes subtleShimmer {
    0%, 100% { opacity: 0.1; }
    50% { opacity: 0.2; }
  }
`

export default function ProfessionalLanding() {
    const stats = [
        { number: '10x', label: 'Faster Applications', icon: ClockIcon },
        { number: '95%', label: 'Success Rate', icon: ChartBarIcon },
        { number: '50K+', label: 'Jobs Applied', icon: RocketLaunchIcon },
        { number: '24/7', label: 'AI Automation', icon: CpuChipIcon },
    ]

    const features = [
        {
            icon: CpuChipIcon,
            title: 'AI-Powered Matching',
            description: 'Advanced algorithms find perfect job matches from thousands of opportunities.',
        },
        {
            icon: SparklesIcon,
            title: 'Smart Resume Optimization',
            description: 'Automatically tailor your resume for each application with AI precision.',
        },
        {
            icon: RocketLaunchIcon,
            title: 'Automated Applications',
            description: 'Apply to hundreds of jobs while you sleep with intelligent automation.',
        },
        {
            icon: ChartBarIcon,
            title: 'Advanced Analytics',
            description: 'Track performance and optimize your job search with data insights.',
        },
    ]

    return (
        <>
            <style>{backgroundAnimations}</style>
            <div className="min-h-screen bg-slate-950 text-white">
                {/* Navigation */}
            <nav className="fixed top-0 w-full z-50 bg-slate-950/90 backdrop-blur-xl border-b border-slate-800/50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex justify-between items-center py-4">
                        <Link to="/" className="flex items-center space-x-3">
                            <div className="h-10 w-10 bg-gradient-to-br from-orange-500 to-amber-500 rounded-xl flex items-center justify-center shadow-lg shadow-orange-500/25">
                                <BoltIcon className="w-6 h-6 text-white" strokeWidth={2.5} />
                            </div>
                            <span className="font-bold text-2xl bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent">
                                JobPilot AI
                            </span>
                        </Link>

                        <div className="hidden md:flex items-center space-x-8">
                            <a href="#features" className="text-slate-300 hover:text-white transition-colors duration-200">Features</a>
                            <a href="#pricing" className="text-slate-300 hover:text-white transition-colors duration-200">Pricing</a>
                            <Link to="/login" className="text-slate-300 hover:text-white transition-colors duration-200">Sign In</Link>
                            <Link
                                to="/register"
                                className="bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-semibold px-6 py-2.5 rounded-xl transition-all duration-200 shadow-lg shadow-orange-500/25 transform hover:scale-105"
                            >
                                Get Started Free
                            </Link>
                        </div>
                    </div>
                </div>
            </nav>

            {/* Hero Section */}
            <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
                {/* Clean Minimal Background */}
                <div className="absolute inset-0 w-full h-full">
                    {/* Simple dark gradient */}
                    <div className="absolute inset-0 bg-gradient-to-b from-slate-950 to-slate-900" />
                    
                    {/* Minimal grid lines */}
                    <div 
                        className="absolute inset-0 opacity-[0.015]"
                        style={{
                            backgroundImage: 'linear-gradient(rgba(148, 163, 184, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(148, 163, 184, 0.1) 1px, transparent 1px)',
                            backgroundSize: '100px 100px'
                        }}
                    />
                    
                    {/* Single accent line */}
                    <div 
                        className="absolute top-1/3 left-0 right-0 h-px bg-gradient-to-r from-transparent via-orange-500/20 to-transparent"
                        style={{ animation: 'subtleShimmer 8s ease-in-out infinite' }}
                    />
                </div>

                <div className="relative z-10 max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
                    {/* Hero Content */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.6 }}
                        className="inline-flex items-center gap-3 px-6 py-3 bg-orange-500/10 border border-orange-500/20 text-orange-300 rounded-full text-sm font-medium mb-8 backdrop-blur-lg"
                    >
                        <SparklesIcon className="w-5 h-5" />
                        <span>AI-Powered Job Search Revolution</span>
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                    </motion.div>

                    <motion.h1
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.1 }}
                        className="text-5xl sm:text-6xl lg:text-7xl xl:text-8xl font-black tracking-tight mb-8 leading-[0.9]"
                    >
                        <span className="block text-white mb-2">Land your next job</span>
                        <span className="block bg-gradient-to-r from-orange-400 via-amber-400 to-orange-500 bg-clip-text text-transparent">
                            10x faster
                        </span>
                        <span className="block text-white mt-2">with AI</span>
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.2 }}
                        className="text-xl sm:text-2xl text-slate-300 mb-12 leading-relaxed max-w-4xl mx-auto"
                    >
                        Transform your job search with intelligent automation. Our AI finds perfect matches,
                        tailors applications, and applies to hundreds of jobs while you focus on interviews.
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.3 }}
                        className="flex flex-col sm:flex-row gap-6 justify-center items-center mb-16"
                    >
                        <Link
                            to="/register"
                            className="group bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold px-10 py-5 rounded-2xl text-lg shadow-2xl shadow-orange-500/25 transform hover:scale-105 transition-all duration-300 flex items-center gap-3"
                        >
                            <RocketLaunchIcon className="w-6 h-6" />
                            Start Free Trial
                            <ArrowRightIcon className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-200" />
                        </Link>

                        <a
                            href="#features"
                            className="group flex items-center gap-3 px-10 py-5 border-2 border-slate-600/50 hover:border-slate-500 text-slate-300 hover:text-white rounded-2xl text-lg backdrop-blur-lg bg-slate-800/20 hover:bg-slate-700/30 transition-all duration-300"
                        >
                            See How It Works
                            <ArrowRightIcon className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-200" />
                        </a>
                    </motion.div>

                    {/* Trust Indicators */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.4 }}
                        className="grid grid-cols-1 sm:grid-cols-3 gap-4 max-w-3xl mx-auto mb-16"
                    >
                        {[
                            { icon: CheckCircleIcon, text: "No credit card required" },
                            { icon: UserGroupIcon, text: "Join 50,000+ professionals" },
                            { icon: ShieldCheckIcon, text: "100% privacy guaranteed" }
                        ].map((item, i) => (
                            <div key={i} className="flex items-center justify-center gap-3 text-sm text-slate-400 bg-slate-800/30 px-6 py-4 rounded-xl border border-slate-700/30 backdrop-blur-lg hover:bg-slate-700/40 transition-all duration-300">
                                <item.icon className="w-5 h-5 text-green-400 flex-shrink-0" />
                                <span>{item.text}</span>
                            </div>
                        ))}
                    </motion.div>

                    {/* Stats */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.5 }}
                        className="grid grid-cols-2 lg:grid-cols-4 gap-8 max-w-4xl mx-auto"
                    >
                        {stats.map((stat, i) => (
                            <div key={i} className="text-center group cursor-pointer">
                                <div className="flex items-center justify-center mb-4">
                                    <stat.icon className="w-8 h-8 text-orange-400 group-hover:scale-110 transition-transform duration-300" />
                                </div>
                                <div className="text-4xl lg:text-5xl font-black bg-gradient-to-r from-orange-400 via-amber-400 to-orange-500 bg-clip-text text-transparent mb-2 group-hover:scale-105 transition-transform duration-300">
                                    {stat.number}
                                </div>
                                <div className="text-sm text-slate-400 font-medium">{stat.label}</div>
                            </div>
                        ))}
                    </motion.div>
                </div>

                {/* Scroll Indicator */}
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 1.2 }}
                    className="absolute bottom-8 left-1/2 transform -translate-x-1/2"
                >
                    <div className="flex flex-col items-center text-slate-400">
                        <span className="text-sm mb-3">Discover More</span>
                        <div className="w-6 h-10 border-2 border-slate-600 rounded-full flex justify-center">
                            <div className="w-1 h-3 bg-orange-400 rounded-full mt-2 animate-bounce"></div>
                        </div>
                    </div>
                </motion.div>
            </section>

            {/* Features Section */}
            <section id="features" className="py-32 relative">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center mb-20">
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                                Powerful Features
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 max-w-3xl mx-auto">
                            Advanced AI technology designed to give you an unfair advantage in your job search
                        </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
                        {features.map((feature, i) => (
                            <motion.div
                                key={i}
                                initial={{ opacity: 0, y: 30 }}
                                whileInView={{ opacity: 1, y: 0 }}
                                viewport={{ once: true }}
                                transition={{ delay: i * 0.1 }}
                                className="group p-8 bg-slate-800/50 rounded-2xl border border-slate-700/50 backdrop-blur-sm hover:bg-slate-800/70 hover:border-slate-600/50 transition-all duration-300"
                            >
                                <div className="inline-flex p-4 rounded-2xl bg-gradient-to-r from-orange-500 to-amber-500 mb-6 group-hover:scale-110 transition-transform duration-300">
                                    <feature.icon className="w-8 h-8 text-white" />
                                </div>
                                <h3 className="text-2xl font-bold mb-4 group-hover:text-orange-400 transition-colors duration-300">
                                    {feature.title}
                                </h3>
                                <p className="text-slate-400 leading-relaxed">
                                    {feature.description}
                                </p>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-32 bg-gradient-to-r from-orange-500/10 to-amber-500/10 border-y border-slate-800/50">
                <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
                    <motion.div
                        initial={{ opacity: 0, y: 30 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                    >
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            Ready to accelerate your
                            <span className="block bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent">
                                career journey?
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 mb-10 max-w-2xl mx-auto">
                            Join thousands of professionals who've transformed their job search with AI automation.
                        </p>
                        <Link
                            to="/register"
                            className="inline-flex items-center gap-3 bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold px-12 py-6 rounded-2xl text-xl shadow-2xl shadow-orange-500/25 transform hover:scale-105 transition-all duration-300"
                        >
                            <RocketLaunchIcon className="w-7 h-7" />
                            Start Your Free Trial
                            <ArrowRightIcon className="w-6 h-6" />
                        </Link>
                    </motion.div>
                </div>
            </section>

            {/* Footer */}
            <footer className="py-16">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="flex flex-col md:flex-row justify-between items-center">
                        <div className="flex items-center space-x-3 mb-4 md:mb-0">
                            <div className="h-10 w-10 bg-gradient-to-br from-orange-500 to-amber-500 rounded-xl flex items-center justify-center">
                                <BoltIcon className="w-6 h-6 text-white" />
                            </div>
                            <span className="font-bold text-2xl bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent">
                                JobPilot AI
                            </span>
                        </div>
                        <div className="flex space-x-6 text-slate-400">
                            <Link to="/privacy" className="hover:text-white transition-colors">Privacy</Link>
                            <Link to="/terms" className="hover:text-white transition-colors">Terms</Link>
                            <a href="mailto:support@jobpilot.ai" className="hover:text-white transition-colors">Support</a>
                        </div>
                    </div>
                    <div className="mt-8 pt-8 border-t border-slate-800 text-center text-slate-400">
                        <p>&copy; 2025 JobPilot AI. Built with precision for ambitious professionals.</p>
                    </div>
                </div>
            </footer>
            </div>
        </>
    )
}
