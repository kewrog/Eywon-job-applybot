import {
    ArrowRightIcon,
    BoltIcon,
    ChartBarIcon,
    CheckCircleIcon,
    ClockIcon,
    CpuChipIcon,
    EnvelopeIcon,
    PlayIcon,
    RocketLaunchIcon,
    ShieldCheckIcon,
    SparklesIcon,
    StarIcon,
    UserGroupIcon
} from '@heroicons/react/24/outline'
import { motion, useScroll, useTransform } from 'framer-motion'
import { Link } from 'react-router-dom'
import AdvancedHero3D from '../components/AdvancedHero3D'

export default function CompleteLanding() {
    const { scrollY } = useScroll()
    const y1 = useTransform(scrollY, [0, 300], [0, 50])
    const y2 = useTransform(scrollY, [0, 300], [0, -50])

    const features = [
        {
            icon: CpuChipIcon,
            title: 'AI-Powered Job Matching',
            description: 'Advanced machine learning algorithms analyze your profile and match you with perfect opportunities from thousands of job boards.',
            color: 'from-orange-500 to-red-500'
        },
        {
            icon: SparklesIcon,
            title: 'Smart Resume Tailoring',
            description: 'Automatically customize your resume for each application, highlighting the most relevant skills and experience.',
            color: 'from-blue-500 to-cyan-500'
        },
        {
            icon: RocketLaunchIcon,
            title: 'Auto-Apply Automation',
            description: 'Apply to hundreds of jobs while you sleep. Our browser automation handles all the tedious form-filling.',
            color: 'from-purple-500 to-pink-500'
        },
        {
            icon: ChartBarIcon,
            title: 'Advanced Analytics',
            description: 'Track every application, monitor response rates, and optimize your job search strategy with real-time data.',
            color: 'from-green-500 to-emerald-500'
        },
        {
            icon: EnvelopeIcon,
            title: 'Smart Follow-ups',
            description: 'Automated, personalized follow-up emails to hiring managers to significantly boost your response rate.',
            color: 'from-yellow-500 to-orange-500'
        },
        {
            icon: ShieldCheckIcon,
            title: 'Privacy & Security',
            description: 'Bank-level encryption and privacy controls ensure your data is always secure and under your control.',
            color: 'from-indigo-500 to-purple-500'
        },
    ]

    const stats = [
        { number: '50K+', label: 'Applications Sent', icon: RocketLaunchIcon },
        { number: '95%', label: 'Success Rate', icon: ChartBarIcon },
        { number: '10x', label: 'Faster Process', icon: ClockIcon },
        { number: '24/7', label: 'AI Automation', icon: CpuChipIcon },
    ]

    const testimonials = [
        {
            quote: "JobPilot AI transformed my job search. I went from 0 interviews to 8 offers in just 3 weeks!",
            author: "Sarah Chen",
            role: "Software Engineer at Google",
            avatar: "SC",
            rating: 5,
            company: "Google"
        },
        {
            quote: "The AI customization is incredible. Every application felt personally crafted. Landed my dream job!",
            author: "Marcus Johnson",
            role: "Product Manager at Microsoft",
            avatar: "MJ",
            rating: 5,
            company: "Microsoft"
        },
        {
            quote: "Finally, a tool that actually works. The automation saved me 40+ hours per week of tedious applications.",
            author: "Emily Rodriguez",
            role: "Data Scientist at Netflix",
            avatar: "ER",
            rating: 5,
            company: "Netflix"
        },
    ]

    const pricing = [
        {
            name: "Free Starter",
            price: "0",
            period: "forever",
            description: "Perfect for trying out our AI-powered job search",
            features: [
                "50 AI job applications",
                "Basic resume optimization",
                "Email support",
                "Job matching algorithm"
            ],
            cta: "Start Free",
            popular: false
        },
        {
            name: "Pro Hunter",
            price: "29",
            period: "month",
            description: "For serious job seekers ready to accelerate their search",
            features: [
                "Unlimited AI applications",
                "Advanced resume tailoring",
                "Priority support",
                "Interview scheduling",
                "Follow-up automation",
                "Advanced analytics"
            ],
            cta: "Start Pro Trial",
            popular: true
        },
        {
            name: "Enterprise",
            price: "99",
            period: "month",
            description: "For teams and career services organizations",
            features: [
                "Everything in Pro",
                "Team management",
                "White-label solution",
                "Custom integrations",
                "Dedicated success manager",
                "SLA guarantee"
            ],
            cta: "Contact Sales",
            popular: false
        }
    ]

    return (
        <div className="min-h-screen bg-slate-950 text-white">
            {/* Navigation */}
            <nav className="fixed top-0 w-full z-50 bg-slate-950/80 backdrop-blur-xl border-b border-slate-800/50">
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
                            <a href="#features" className="text-slate-300 hover:text-white transition-colors">Features</a>
                            <a href="#pricing" className="text-slate-300 hover:text-white transition-colors">Pricing</a>
                            <a href="#testimonials" className="text-slate-300 hover:text-white transition-colors">Reviews</a>
                            <Link to="/login" className="text-slate-300 hover:text-white transition-colors">Sign In</Link>
                            <Link
                                to="/register"
                                className="bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-semibold px-6 py-2.5 rounded-xl transition-all duration-200 shadow-lg shadow-orange-500/25"
                            >
                                Get Started Free
                            </Link>
                        </div>
                    </div>
                </div>
            </nav>

            {/* Hero Section */}
            <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
                {/* Advanced 3D Background */}
                <AdvancedHero3D />

                <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
                    {/* Hero Badge */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.6 }}
                        className="inline-flex items-center gap-2 px-6 py-3 bg-orange-500/10 border border-orange-500/20 text-orange-300 rounded-full text-sm font-medium mb-8 backdrop-blur-lg"
                    >
                        <SparklesIcon className="w-5 h-5" />
                        <span>AI-Powered Job Search Revolution</span>
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                    </motion.div>

                    {/* Main Headline */}
                    <motion.h1
                        initial={{ opacity: 0, y: 30 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.1 }}
                        className="text-5xl sm:text-6xl lg:text-7xl xl:text-8xl font-black tracking-tight mb-8 leading-[0.9]"
                    >
                        <span className="block text-white">Land your next job</span>
                        <span className="block bg-gradient-to-r from-orange-400 via-amber-400 to-orange-500 bg-clip-text text-transparent">
                            10x faster
                        </span>
                        <span className="block text-white">with AI</span>
                    </motion.h1>

                    {/* Subtitle */}
                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.2 }}
                        className="text-xl sm:text-2xl text-slate-300 mb-12 leading-relaxed max-w-4xl mx-auto"
                    >
                        Stop wasting hours on job applications. Our advanced AI finds perfect matches,
                        tailors your resume, and auto-applies to hundreds of jobs while you focus on landing interviews.
                    </motion.p>

                    {/* CTA Buttons */}
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.8, delay: 0.3 }}
                        className="flex flex-col sm:flex-row gap-4 justify-center items-center mb-16"
                    >
                        <Link
                            to="/register"
                            className="group relative bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold px-10 py-5 rounded-2xl text-lg shadow-2xl shadow-orange-500/25 transform hover:scale-105 transition-all duration-200 flex items-center gap-3"
                        >
                            <RocketLaunchIcon className="w-6 h-6" />
                            Start Free Trial
                            <ArrowRightIcon className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-200" />
                        </Link>

                        <button className="group flex items-center gap-3 px-10 py-5 border-2 border-slate-600 hover:border-slate-500 text-slate-300 hover:text-white rounded-2xl text-lg backdrop-blur-lg bg-slate-800/20 hover:bg-slate-700/30 transition-all duration-200">
                            <PlayIcon className="w-6 h-6" />
                            Watch Demo
                        </button>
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
                            { icon: UserGroupIcon, text: "Join 50,000+ job seekers" },
                            { icon: ShieldCheckIcon, text: "100% privacy guaranteed" }
                        ].map((item, i) => (
                            <div key={i} className="flex items-center justify-center gap-3 text-sm text-slate-400 bg-slate-800/30 px-6 py-4 rounded-xl border border-slate-700/30 backdrop-blur-lg">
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
                            <div key={i} className="text-center group">
                                <div className="flex items-center justify-center mb-3">
                                    <stat.icon className="w-8 h-8 text-orange-400 group-hover:scale-110 transition-transform duration-200" />
                                </div>
                                <div className="text-4xl lg:text-5xl font-black bg-gradient-to-r from-orange-400 via-amber-400 to-orange-500 bg-clip-text text-transparent mb-2">
                                    {stat.number}
                                </div>
                                <div className="text-sm text-slate-400 font-medium">{stat.label}</div>
                            </div>
                        ))}
                    </motion.div>
                </div>

                {/* Scroll indicator */}
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 1 }}
                    className="absolute bottom-8 left-1/2 transform -translate-x-1/2"
                >
                    <div className="flex flex-col items-center text-slate-400">
                        <span className="text-sm mb-2">Scroll to explore</span>
                        <div className="w-6 h-10 border-2 border-slate-600 rounded-full flex justify-center">
                            <div className="w-1 h-3 bg-orange-400 rounded-full mt-2 animate-bounce"></div>
                        </div>
                    </div>
                </motion.div>
            </section>

            {/* Features Section */}
            <section id="features" className="py-32 relative">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <motion.div
                        style={{ y: y1 }}
                        className="text-center mb-20"
                    >
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            <span className="bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                                Revolutionary Features
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 max-w-3xl mx-auto">
                            Powered by cutting-edge AI technology to give you an unfair advantage in your job search
                        </p>
                    </motion.div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
                        {features.map((feature, i) => (
                            <motion.div
                                key={i}
                                initial={{ opacity: 0, y: 30 }}
                                whileInView={{ opacity: 1, y: 0 }}
                                viewport={{ once: true }}
                                transition={{ delay: i * 0.1 }}
                                className="group p-8 bg-slate-800/50 rounded-2xl border border-slate-700/50 backdrop-blur-sm hover:bg-slate-800/70 transition-all duration-300"
                            >
                                <div className={`inline-flex p-4 rounded-2xl bg-gradient-to-r ${feature.color} mb-6 group-hover:scale-110 transition-transform duration-300`}>
                                    <feature.icon className="w-8 h-8 text-white" />
                                </div>
                                <h3 className="text-2xl font-bold mb-4 group-hover:text-orange-400 transition-colors">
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

            {/* Testimonials */}
            <section id="testimonials" className="py-32 bg-slate-900/50">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <motion.div
                        style={{ y: y2 }}
                        className="text-center mb-20"
                    >
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            <span className="bg-gradient-to-r from-green-400 to-blue-500 bg-clip-text text-transparent">
                                Success Stories
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 max-w-3xl mx-auto">
                            Join thousands of professionals who transformed their careers with JobPilot AI
                        </p>
                    </motion.div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                        {testimonials.map((testimonial, i) => (
                            <motion.div
                                key={i}
                                initial={{ opacity: 0, scale: 0.9 }}
                                whileInView={{ opacity: 1, scale: 1 }}
                                viewport={{ once: true }}
                                transition={{ delay: i * 0.1 }}
                                className="p-8 bg-slate-800/50 rounded-2xl border border-slate-700/50 backdrop-blur-sm"
                            >
                                <div className="flex items-center mb-4">
                                    {[...Array(testimonial.rating)].map((_, i) => (
                                        <StarIcon key={i} className="w-5 h-5 text-yellow-400 fill-current" />
                                    ))}
                                </div>
                                <p className="text-slate-300 mb-6 text-lg leading-relaxed">"{testimonial.quote}"</p>
                                <div className="flex items-center">
                                    <div className="w-12 h-12 bg-gradient-to-r from-orange-500 to-amber-500 rounded-full flex items-center justify-center text-white font-bold mr-4">
                                        {testimonial.avatar}
                                    </div>
                                    <div>
                                        <div className="font-semibold text-white">{testimonial.author}</div>
                                        <div className="text-slate-400 text-sm">{testimonial.role}</div>
                                    </div>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Pricing */}
            <section id="pricing" className="py-32">
                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                    <div className="text-center mb-20">
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            <span className="bg-gradient-to-r from-purple-400 to-pink-500 bg-clip-text text-transparent">
                                Simple Pricing
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 max-w-3xl mx-auto">
                            Choose the plan that fits your career goals. No hidden fees, cancel anytime.
                        </p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
                        {pricing.map((plan, i) => (
                            <motion.div
                                key={i}
                                initial={{ opacity: 0, y: 30 }}
                                whileInView={{ opacity: 1, y: 0 }}
                                viewport={{ once: true }}
                                transition={{ delay: i * 0.1 }}
                                className={`relative p-8 rounded-2xl border backdrop-blur-sm ${plan.popular
                                        ? 'bg-gradient-to-b from-orange-500/10 to-amber-500/10 border-orange-500/50 scale-105'
                                        : 'bg-slate-800/50 border-slate-700/50'
                                    }`}
                            >
                                {plan.popular && (
                                    <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                                        <span className="bg-gradient-to-r from-orange-500 to-amber-500 text-white px-6 py-2 rounded-full text-sm font-bold">
                                            Most Popular
                                        </span>
                                    </div>
                                )}

                                <div className="text-center mb-8">
                                    <h3 className="text-2xl font-bold mb-2">{plan.name}</h3>
                                    <div className="mb-4">
                                        <span className="text-5xl font-black">${plan.price}</span>
                                        <span className="text-slate-400">/{plan.period}</span>
                                    </div>
                                    <p className="text-slate-400">{plan.description}</p>
                                </div>

                                <ul className="space-y-4 mb-8">
                                    {plan.features.map((feature, j) => (
                                        <li key={j} className="flex items-center">
                                            <CheckCircleIcon className="w-5 h-5 text-green-400 mr-3 flex-shrink-0" />
                                            <span className="text-slate-300">{feature}</span>
                                        </li>
                                    ))}
                                </ul>

                                <Link
                                    to="/register"
                                    className={`w-full py-4 px-6 rounded-xl font-semibold text-center block transition-all duration-200 ${plan.popular
                                            ? 'bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white shadow-lg shadow-orange-500/25'
                                            : 'bg-slate-700 hover:bg-slate-600 text-white'
                                        }`}
                                >
                                    {plan.cta}
                                </Link>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-32 bg-gradient-to-r from-orange-500/10 to-amber-500/10">
                <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
                    <motion.div
                        initial={{ opacity: 0, y: 30 }}
                        whileInView={{ opacity: 1, y: 0 }}
                        viewport={{ once: true }}
                    >
                        <h2 className="text-4xl lg:text-6xl font-black mb-6">
                            Ready to transform your
                            <span className="block bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent">
                                job search?
                            </span>
                        </h2>
                        <p className="text-xl text-slate-400 mb-10 max-w-2xl mx-auto">
                            Join thousands of professionals who've accelerated their careers with AI-powered job search automation.
                        </p>
                        <Link
                            to="/register"
                            className="inline-flex items-center gap-3 bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 text-white font-bold px-12 py-6 rounded-2xl text-xl shadow-2xl shadow-orange-500/25 transform hover:scale-105 transition-all duration-200"
                        >
                            <RocketLaunchIcon className="w-7 h-7" />
                            Start Your Free Trial
                            <ArrowRightIcon className="w-6 h-6" />
                        </Link>
                    </motion.div>
                </div>
            </section>

            {/* Footer */}
            <footer className="py-16 border-t border-slate-800">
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
                        <p>&copy; 2025 JobPilot AI. All rights reserved. Built with ❤️ for job seekers everywhere.</p>
                    </div>
                </div>
            </footer>
        </div>
    )
}
