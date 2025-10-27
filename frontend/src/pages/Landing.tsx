import { useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { motion } from 'framer-motion'
import Hero3D from '../components/Hero3D'
import { 
  BoltIcon, 
  SparklesIcon,
  RocketLaunchIcon,
  ChartBarIcon,
  EnvelopeIcon,
  DocumentTextIcon,
  CheckCircleIcon,
  ArrowRightIcon
} from '@heroicons/react/24/outline'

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
      avatar: "SC"
    },
    {
      quote: "I went from 5 applications per week to 50. The response rate actually improved too!",
      author: "Michael Torres",
      role: "Product Manager at Meta",
      avatar: "MT"
    },
    {
      quote: "This is the future of job hunting. I got 3 offers in my first month using JobPilot.",
      author: "Emily Rodriguez",
      role: "Data Scientist at Amazon",
      avatar: "ER"
    },
  ]

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="w-full border-b bg-white/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2">
            <div className="h-9 w-9 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-lg flex items-center justify-center shadow-lg">
              <BoltIcon className="w-6 h-6 text-white" strokeWidth={2.5} />
            </div>
            <span className="font-bold text-xl bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
              JobPilot AI
            </span>
          </Link>
          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-gray-600">
            <a href="#features" className="hover:text-gray-900 transition">Features</a>
            <a href="#how-it-works" className="hover:text-gray-900 transition">How it works</a>
            <a href="#testimonials" className="hover:text-gray-900 transition">Testimonials</a>
            <a href="#pricing" className="hover:text-gray-900 transition">Pricing</a>
          </nav>
          <div className="flex items-center gap-3">
            <Link 
              to="/login" 
              className="hidden sm:inline text-sm font-medium text-gray-700 hover:text-gray-900 transition"
            >
              Sign in
            </Link>
            <Link 
              to="/register" 
              className="btn-primary flex items-center gap-2"
            >
              Get started free
              <ArrowRightIcon className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-indigo-50 via-purple-50 to-white -z-10" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-indigo-100 text-indigo-700 rounded-full text-sm font-medium mb-6">
                <SparklesIcon className="w-4 h-4" />
                AI-Powered Job Search Automation
              </div>
              <h1 className="text-5xl lg:text-6xl font-extrabold tracking-tight text-gray-900 mb-6">
                Land your next job{' '}
                <span className="bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                  10x faster
                </span>{' '}
                with AI
              </h1>
              <p className="text-xl text-gray-600 mb-8 leading-relaxed">
                Stop wasting hours on job applications. JobPilot AI finds perfect matches, tailors your resume, and auto-applies to hundreds of jobs—so you can focus on landing interviews, not filling forms.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 mb-8">
                <Link to="/register" className="btn-primary text-lg px-8 py-4 flex items-center justify-center gap-2">
                  Start free trial
                  <ArrowRightIcon className="w-5 h-5" />
                </Link>
                <a 
                  href="#how-it-works" 
                  className="btn-secondary text-lg px-8 py-4 flex items-center justify-center"
                >
                  See how it works
                </a>
              </div>
              <p className="text-sm text-gray-500">
                ✓ No credit card required &nbsp;•&nbsp; ✓ 50 free applications &nbsp;•&nbsp; ✓ Cancel anytime
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.8, delay: 0.2 }}
              className="relative h-[500px]"
            >
              <Hero3D />
            </motion.div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="border-y bg-gray-50">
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
                <div className="text-4xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent mb-2">
                  {stat.value}
                </div>
                <div className="text-sm text-gray-600">{stat.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Everything you need to accelerate your job search
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Powerful AI-driven features that automate every step of your job application process
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, idx) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.1 }}
                className="group p-8 bg-white border border-gray-200 rounded-2xl hover:shadow-xl hover:border-indigo-200 transition-all duration-300"
              >
                <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                  <feature.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600">
                  {feature.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-24 bg-gradient-to-br from-indigo-50 to-purple-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Get hired in 3 simple steps
            </h2>
            <p className="text-xl text-gray-600">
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
                <div className="bg-white p-8 rounded-2xl shadow-lg border border-indigo-100">
                  <div className="text-6xl font-bold text-indigo-100 mb-4">{item.step}</div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-3">{item.title}</h3>
                  <p className="text-gray-600">{item.description}</p>
                </div>
                {idx < 2 && (
                  <div className="hidden md:block absolute top-1/2 -right-4 transform -translate-y-1/2">
                    <ArrowRightIcon className="w-8 h-8 text-indigo-300" />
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
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Loved by job seekers worldwide
            </h2>
            <p className="text-xl text-gray-600">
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
                className="bg-white p-8 rounded-2xl shadow-lg border border-gray-100"
              >
                <div className="flex gap-1 mb-4">
                  {[...Array(5)].map((_, i) => (
                    <svg key={i} className="w-5 h-5 text-yellow-400" fill="currentColor" viewBox="0 0 20 20">
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                    </svg>
                  ))}
                </div>
                <p className="text-gray-700 mb-6 italic">"{testimonial.quote}"</p>
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center text-white font-semibold">
                    {testimonial.avatar}
                  </div>
                  <div>
                    <div className="font-semibold text-gray-900">{testimonial.author}</div>
                    <div className="text-sm text-gray-600">{testimonial.role}</div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 bg-gradient-to-br from-indigo-600 to-purple-700">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2 className="text-4xl lg:text-5xl font-bold text-white mb-6">
              Ready to 10x your job search?
            </h2>
            <p className="text-xl text-indigo-100 mb-8 max-w-2xl mx-auto">
              Join thousands of job seekers who are landing their dream jobs faster with AI-powered automation.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link 
                to="/register" 
                className="bg-white text-indigo-600 hover:bg-gray-50 font-semibold px-8 py-4 rounded-lg transition-colors duration-200 flex items-center justify-center gap-2"
              >
                Start free trial
                <ArrowRightIcon className="w-5 h-5" />
              </Link>
              <a 
                href="#pricing" 
                className="border-2 border-white text-white hover:bg-white/10 font-semibold px-8 py-4 rounded-lg transition-colors duration-200"
              >
                View pricing
              </a>
            </div>
            <p className="text-indigo-200 mt-6 text-sm">
              ✓ 50 free applications &nbsp;•&nbsp; ✓ No credit card required &nbsp;•&nbsp; ✓ Cancel anytime
            </p>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className="h-8 w-8 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-lg flex items-center justify-center">
                  <BoltIcon className="w-5 h-5 text-white" strokeWidth={2.5} />
                </div>
                <span className="font-bold text-white">JobPilot AI</span>
              </div>
              <p className="text-sm">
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
          <div className="border-t border-gray-800 pt-8 text-sm text-center">
            <p>© 2025 JobPilot AI. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
