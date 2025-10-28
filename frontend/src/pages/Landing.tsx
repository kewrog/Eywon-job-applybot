import {
  ArrowRightIcon,
  BoltIcon,
  ChartBarIcon,
  CheckCircleIcon,
  DocumentTextIcon,
  EnvelopeIcon,
  RocketLaunchIcon,
  SparklesIcon,
  StarIcon,
} from '@heroicons/react/24/outline'
import { motion } from 'framer-motion'
import { useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import Simple3DBackground from '../components/Simple3DBackground'

// CSS animations for background
const backgroundAnimations = `
  @keyframes subtleShimmer {
    0%, 100% { opacity: 0.1; }
    50% { opacity: 0.2; }
  }
`

export default function Landing() {
  const { user } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    if (user) navigate('/app')
  }, [user, navigate])

  const features = [
    {
      icon: BoltIcon,
      title: 'AI-Powered Job Matching',
      description: 'Our AI scans thousands of job boards daily, finding roles that perfectly match your skills and preferences.',
    },
    {
      icon: SparklesIcon,
      title: 'Smart Resume Tailoring',
      description: 'Automatically customizes your resume for each application, highlighting the most relevant experience.',
    },
    {
      icon: RocketLaunchIcon,
      title: 'Auto-Apply Automation',
      description: 'Apply to hundreds of jobs while you sleep. Our browser automation handles the tedious form-filling.',
    },
    {
      icon: ChartBarIcon,
      title: 'Advanced Analytics',
      description: 'Track every application, response rate, and optimize your job search strategy with data.',
    },
    {
      icon: EnvelopeIcon,
      title: 'Email Follow-ups',
      description: 'Automated, personalized follow-up emails to hiring managers to boost your response rate.',
    },
    {
      icon: DocumentTextIcon,
      title: 'Application Tracking',
      description: 'Never lose track of an application. See everything in one beautiful dashboard.',
    },
  ]

  const stats = [
    { label: 'Jobs Processed', value: '1M+' },
    { label: 'Applications Sent', value: '500K+' },
    { label: 'Success Rate', value: '87%' },
    { label: 'Time Saved', value: '100hrs+' },
  ]

  const testimonials = [
    {
      quote: "JobPilot AI helped me land my dream job in just 2 weeks. The automation is incredible!",
      author: "Sarah Chen",
      role: "Software Engineer at Google",
      avatar: "SC",
      rating: 5
    },
    {
      quote: "I went from 5 applications per week to 50. The response rate actually improved too!",
      author: "Michael Torres",
      role: "Product Manager at Meta",
      avatar: "MT",
      rating: 5
    },
    {
      quote: "This is the future of job hunting. I got 3 offers in my first month using JobPilot.",
      author: "Emily Rodriguez",
      role: "Data Scientist at Amazon",
      avatar: "ER",
      rating: 5
    },
  ]

  return (
    <>
      <style>{backgroundAnimations}</style>
      <div className="min-h-screen bg-slate-950">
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
            <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-400">
              <a href="#features" className="hover:text-slate-100 transition">Features</a>
              <a href="#how-it-works" className="hover:text-slate-100 transition">How it works</a>
              <a href="#testimonials" className="hover:text-slate-100 transition">Testimonials</a>
              <a href="#pricing" className="hover:text-slate-100 transition">Pricing</a>
            </nav>
            <div className="flex items-center gap-3">
              <Link
                to="/login"
                className="hidden sm:inline text-sm font-medium text-slate-300 hover:text-white transition"
              >
                Sign in
              </Link>
              <Link
                to="/register"
                className="btn-primary flex items-center gap-2 text-sm"
              >
                Get started free
                <ArrowRightIcon className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </header>

        {/* Hero Section */}
        <section className="relative overflow-hidden min-h-screen flex items-center">
          {/* Simple Professional 3D Background */}
          <Simple3DBackground />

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
                  href="#how-it-works"
                  className="group border-2 border-slate-500/50 hover:border-slate-400 text-slate-300 hover:text-white px-8 py-4 rounded-xl text-lg backdrop-blur-lg bg-slate-800/20 hover:bg-slate-700/30 transition-all duration-200 flex items-center gap-3"
                >
                  See how it works
                  <svg className="w-5 h-5 group-hover:scale-110 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1m4 0h1m-6 4h1m4 0h1" />
                  </svg>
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

        {/* Stats Section */}
        <section className="border-y border-slate-800/50 bg-slate-900/30 backdrop-blur-sm">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
              {stats.map((stat, idx) => (
                <motion.div
                  key={stat.label}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: idx * 0.1 }}
                  className="text-center"
                >
                  <div className="text-4xl lg:text-5xl font-bold bg-gradient-to-r from-orange-400 to-amber-400 bg-clip-text text-transparent mb-2">
                    {stat.value}
                  </div>
                  <div className="text-sm text-slate-400">{stat.label}</div>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section id="features" className="py-24 relative">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h2 className="text-4xl lg:text-5xl font-bold text-white mb-4">
                Everything you need to accelerate your job search
              </h2>
              <p className="text-xl text-slate-400 max-w-2xl mx-auto">
                Powerful AI-driven features that automate every step of your job application process
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {features.map((feature, idx) => (
                <motion.div
                  key={feature.title}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: idx * 0.1 }}
                  className="group card-hover p-8"
                >
                  <div className="w-14 h-14 bg-gradient-to-br from-orange-600 to-orange-500 rounded-2xl flex items-center justify-center mb-5 group-hover:scale-110 transition-transform shadow-lg shadow-orange-500/25">
                    <feature.icon className="w-7 h-7 text-white" />
                  </div>
                  <h3 className="text-xl font-semibold text-white mb-3">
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

        {/* How It Works */}
        <section id="how-it-works" className="py-24 bg-gradient-to-b from-slate-950 via-orange-950/20 to-slate-950 relative">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h2 className="text-4xl lg:text-5xl font-bold text-white mb-4">
                Get hired in 3 simple steps
              </h2>
              <p className="text-xl text-slate-400">
                Your personal AI job application assistant
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {[
                { step: '01', title: 'Set Your Preferences', description: 'Tell us your dream job criteria—role, location, salary, and company culture.' },
                { step: '02', title: 'AI Finds & Applies', description: 'Our AI scans job boards, tailors your resume, and auto-applies on your behalf.' },
                { step: '03', title: 'Track & Interview', description: 'Monitor applications in your dashboard and prepare for interviews that matter.' },
              ].map((item, idx) => (
                <motion.div
                  key={item.step}
                  initial={{ opacity: 0, x: -20 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: idx * 0.2 }}
                  className="relative"
                >
                  <div className="card-hover p-8">
                    <div className="text-7xl font-bold text-orange-500/10 mb-4">{item.step}</div>
                    <h3 className="text-2xl font-semibold text-white mb-3">{item.title}</h3>
                    <p className="text-slate-400 leading-relaxed">{item.description}</p>
                  </div>
                  {idx < 2 && (
                    <div className="hidden md:block absolute top-1/2 -right-4 transform -translate-y-1/2 z-10">
                      <ArrowRightIcon className="w-8 h-8 text-orange-500/30" />
                    </div>
                  )}
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* Testimonials */}
        <section id="testimonials" className="py-24">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-16">
              <h2 className="text-4xl lg:text-5xl font-bold text-white mb-4">
                Loved by job seekers worldwide
              </h2>
              <p className="text-xl text-slate-400">
                See what our users are saying about JobPilot AI
              </p>
            </div>

            <div className="grid md:grid-cols-3 gap-8">
              {testimonials.map((testimonial, idx) => (
                <motion.div
                  key={idx}
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true }}
                  transition={{ delay: idx * 0.1 }}
                  className="card-hover p-8"
                >
                  <div className="flex gap-1 mb-4">
                    {[...Array(testimonial.rating)].map((_, i) => (
                      <StarIcon key={i} className="w-5 h-5 text-orange-400 fill-orange-400" />
                    ))}
                  </div>
                  <p className="text-slate-300 mb-6 italic leading-relaxed">"{testimonial.quote}"</p>
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 bg-gradient-to-br from-orange-600 to-orange-500 rounded-full flex items-center justify-center text-white font-semibold shadow-lg">
                      {testimonial.avatar}
                    </div>
                    <div>
                      <div className="font-semibold text-white">{testimonial.author}</div>
                      <div className="text-sm text-slate-400">{testimonial.role}</div>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-24 bg-gradient-to-br from-orange-600 via-orange-500 to-amber-600 relative overflow-hidden">
          <div className="absolute inset-0 opacity-10" style={{
            backgroundImage: 'linear-gradient(rgba(255,255,255,0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.1) 1px, transparent 1px)',
            backgroundSize: '50px 50px'
          }} />
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
            >
              <h2 className="text-4xl lg:text-6xl font-bold text-white mb-6">
                Ready to 10x your job search?
              </h2>
              <p className="text-xl text-orange-50 mb-10 max-w-2xl mx-auto leading-relaxed">
                Join thousands of job seekers who are landing their dream jobs faster with AI-powered automation.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Link
                  to="/register"
                  className="bg-white text-orange-600 hover:bg-slate-50 font-bold px-10 py-5 rounded-xl transition-all duration-300 flex items-center justify-center gap-2 shadow-2xl hover:scale-105"
                >
                  Start free trial
                  <ArrowRightIcon className="w-5 h-5" />
                </Link>
                <a
                  href="#pricing"
                  className="border-2 border-white text-white hover:bg-white/10 font-bold px-10 py-5 rounded-xl transition-all duration-300 backdrop-blur-sm"
                >
                  View pricing
                </a>
              </div>
              <div className="flex flex-wrap justify-center items-center gap-6 text-white/90 mt-8 text-sm">
                <div className="flex items-center gap-2">
                  <CheckCircleIcon className="w-5 h-5" />
                  50 free applications
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircleIcon className="w-5 h-5" />
                  No credit card required
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircleIcon className="w-5 h-5" />
                  Cancel anytime
                </div>
              </div>
            </motion.div>
          </div>
        </section>

        {/* Footer */}
        <footer className="bg-slate-950 border-t border-slate-800/50 text-slate-400 py-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="grid md:grid-cols-4 gap-8 mb-8">
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <div className="h-8 w-8 bg-gradient-to-br from-orange-600 to-orange-500 rounded-lg flex items-center justify-center shadow-lg">
                    <BoltIcon className="w-5 h-5 text-white" strokeWidth={2.5} />
                  </div>
                  <span className="font-bold text-white">JobPilot AI</span>
                </div>
                <p className="text-sm leading-relaxed">
                  AI-powered job application automation platform helping you land your dream job faster.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-4">Product</h4>
                <ul className="space-y-2 text-sm">
                  <li><a href="#features" className="hover:text-white transition">Features</a></li>
                  <li><a href="#pricing" className="hover:text-white transition">Pricing</a></li>
                  <li><a href="#how-it-works" className="hover:text-white transition">How it works</a></li>
                </ul>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-4">Company</h4>
                <ul className="space-y-2 text-sm">
                  <li><Link to="/privacy" className="hover:text-white transition">Privacy</Link></li>
                  <li><Link to="/terms" className="hover:text-white transition">Terms</Link></li>
                </ul>
              </div>
              <div>
                <h4 className="font-semibold text-white mb-4">Connect</h4>
                <ul className="space-y-2 text-sm">
                  <li><a href="#" className="hover:text-white transition">Twitter</a></li>
                  <li><a href="#" className="hover:text-white transition">LinkedIn</a></li>
                  <li><a href="#" className="hover:text-white transition">Support</a></li>
                </ul>
              </div>
            </div>
            <div className="border-t border-slate-800 pt-8 text-sm text-center">
              <p>© 2025 JobPilot AI. All rights reserved.</p>
            </div>
          </div>
        </footer>
      </div>
    </>
  )
}
