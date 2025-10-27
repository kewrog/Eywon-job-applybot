import { useEffect, useState, Suspense } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { useAuth } from '../contexts/AuthContext'
import toast from 'react-hot-toast'
import { motion } from 'framer-motion'
import Hero3D from '../components/Hero3D'
import AnimatedSection from '../components/AnimatedSection'

interface LoginForm {
  email: string
  password: string
}

export default function Landing() {
  const [isLoading, setIsLoading] = useState(false)
  const { login, user } = useAuth()
  const navigate = useNavigate()

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginForm>()

  const onSubmit = async (data: LoginForm) => {
    setIsLoading(true)
    try {
      await login(data.email, data.password)
      toast.success('Welcome back!')
      navigate('/app')
    } catch (error: any) {
      toast.error(error?.response?.data?.detail || 'Login failed')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    if (user) navigate('/app')
  }, [user, navigate])

  return (
    <div className="min-h-screen bg-white flex flex-col">
      {/* Header */}
      <header className="w-full border-b bg-white/70 backdrop-blur sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-9 w-9 bg-gradient-to-br from-indigo-600 to-purple-600 rounded-lg flex items-center justify-center shadow-md">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <span className="font-bold text-xl bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">JobPilot AI</span>
          </div>
          <nav className="hidden md:flex items-center gap-6 text-sm text-gray-600">
            <a href="#features" className="hover:text-gray-900">Features</a>
            <a href="#how-it-works" className="hover:text-gray-900">How it works</a>
            <a href="#pricing" className="hover:text-gray-900">Pricing</a>
            <a href="#about" className="hover:text-gray-900">About</a>
          </nav>
          <div className="flex items-center gap-3">
            <Link to="/register" className="hidden sm:inline text-sm text-gray-700 hover:text-gray-900">Create account</Link>
            <a href="#signin" className="btn-primary">Sign in</a>
          </div>
        </div>
      </header>

      {/* Hero with 3D */}
      <section className="relative overflow-hidden min-h-[600px]">
        <div className="absolute inset-0 -z-10 bg-gradient-to-b from-primary-50 to-white" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 grid md:grid-cols-2 gap-10 items-center">
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8 }}
          >
            <motion.h1 
              className="text-4xl sm:text-5xl font-extrabold tracking-tight text-gray-900"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.2 }}
            >
              Land your next job <span className="text-primary-600">10x faster</span> with AI
            </motion.h1>
            <motion.p 
              className="mt-6 text-lg text-gray-600"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.4 }}
            >
              JobPilot AI finds, scores, and applies to jobs for you. Tailored resumes, smart email outreach, and a dashboard to track everything—so you can focus on interviews, not forms.
            </motion.p>
            <motion.div 
              className="mt-8 flex flex-col sm:flex-row gap-3"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: 0.6 }}
            >
              <a href="#signin" className="btn-primary">Get started</a>
              <a href="#features" className="btn-secondary">See features</a>
            </motion.div>
            <motion.div 
              className="mt-6 text-sm text-gray-500"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.8, delay: 0.8 }}
            >
              No credit card required to start.
            </motion.div>
          </motion.div>
          <motion.div 
            className="h-[500px] relative"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1, delay: 0.3 }}
          >
            <Suspense fallback={
              <div className="w-full h-full flex items-center justify-center bg-gradient-to-br from-primary-100 to-primary-50 rounded-2xl">
                <div className="text-gray-400">Loading 3D...</div>
              </div>
            }>
              <Hero3D />
            </Suspense>
          </motion.div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="bg-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <AnimatedSection>
            <h2 className="text-2xl font-bold text-gray-900">Everything you need to automate your job search</h2>
          </AnimatedSection>
          <div className="mt-8 grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              { title: 'Smart Matching', desc: 'We parse JDs and score fit using your profile and experience.' },
              { title: 'Auto-Apply', desc: 'Automated, human-quality applications with retries and tracking.' },
              { title: 'Resume Tailoring', desc: 'AI generates role-specific resumes and cover letters.' },
              { title: 'Provider Integrations', desc: 'Greenhouse, Lever, Workday, Ashby, and more.' },
              { title: 'Email Outreach', desc: 'Find and contact hiring managers with personalized emails.' },
              { title: 'Usage and Billing', desc: 'Transparent usage, plan limits, and Stripe billing.' },
            ].map((f, i) => (
              <AnimatedSection key={f.title} delay={i * 0.1}>
                <motion.div 
                  className="p-5 rounded-lg border bg-white h-full"
                  whileHover={{ y: -5, boxShadow: "0 10px 30px rgba(0,0,0,0.1)" }}
                  transition={{ duration: 0.3 }}
                >
                  <div className="h-10 w-10 rounded bg-primary-100 border border-primary-200 mb-3" />
                  <div className="font-semibold text-gray-900">{f.title}</div>
                  <div className="mt-1 text-sm text-gray-600">{f.desc}</div>
                </motion.div>
              </AnimatedSection>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="bg-gray-50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-2xl font-bold text-gray-900">How it works</h2>
          <ol className="mt-6 grid md:grid-cols-4 gap-6 text-sm text-gray-700">
            {[
              'Connect providers and import your profile',
              'We fetch and deduplicate jobs that match you',
              'AI tailors your resume and applies automatically',
              'Track applications, emails, and offers in one place',
            ].map((t, i) => (
              <li key={i} className="p-5 bg-white rounded-lg border">
                <div className="text-primary-600 font-bold">Step {i + 1}</div>
                <div className="mt-1">{t}</div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Pricing teaser */}
      <section id="pricing" className="bg-white py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-2xl font-bold text-gray-900">Simple, transparent pricing</h2>
          <div className="mt-8 grid md:grid-cols-3 gap-6">
            {[
              { name: 'Starter', price: '$0', perks: ['100 AI credits', 'Basic automation', 'Community support'] },
              { name: 'Pro', price: '$29/mo', perks: ['2,000 AI credits', 'Auto-apply', 'Priority support'] },
              { name: 'Scale', price: '$79/mo', perks: ['Unlimited AI credits', 'Advanced providers', 'SLA support'] },
            ].map((p) => (
              <div key={p.name} className="p-6 border rounded-lg bg-white">
                <div className="text-sm text-gray-500">{p.name}</div>
                <div className="mt-1 text-3xl font-extrabold">{p.price}</div>
                <ul className="mt-4 text-sm text-gray-700 space-y-2">
                  {p.perks.map((perk) => (
                    <li key={perk} className="flex items-start gap-2">
                      <span className="mt-1 h-2 w-2 rounded-full bg-primary-500" />
                      <span>{perk}</span>
                    </li>
                  ))}
                </ul>
                <a href="#signin" className="btn-primary mt-6 inline-flex">Start now</a>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Sign in / CTA */}
      <section id="signin" className="bg-gray-50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid md:grid-cols-2 gap-10 items-start">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Sign in to your account</h2>
            <p className="mt-2 text-gray-600 text-sm">New here? <Link to="/register" className="text-primary-600 hover:text-primary-500">Create a free account</Link></p>
            <form className="mt-6 space-y-4 max-w-md" onSubmit={handleSubmit(onSubmit)}>
              <div>
                <label htmlFor="email" className="block text-sm font-medium text-gray-700">Email</label>
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  {...register('email', { required: 'Email is required' })}
                  className="input-field mt-1"
                />
                {errors.email && <p className="mt-1 text-sm text-red-600">{errors.email.message}</p>}
              </div>
              <div>
                <label htmlFor="password" className="block text-sm font-medium text-gray-700">Password</label>
                <input
                  id="password"
                  type="password"
                  autoComplete="current-password"
                  {...register('password', { required: 'Password is required' })}
                  className="input-field mt-1"
                />
                {errors.password && <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>}
              </div>
              <button type="submit" disabled={isLoading} className="btn-primary w-full sm:w-auto">
                {isLoading ? 'Signing in…' : 'Sign in'}
              </button>
              <button
                type="button"
                className="btn-secondary w-full sm:w-auto mt-3 sm:mt-0 sm:ml-3"
                onClick={async () => {
                  try {
                    const r = await fetch('/api/v1/auth/oauth/google/login')
                    const d = await r.json()
                    if (d?.auth_url) window.location.href = d.auth_url
                  } catch {}
                }}
              >
                Continue with Google
              </button>
            </form>
          </div>
          <div className="bg-white p-6 rounded-lg border">
            <h3 className="font-semibold text-gray-900">Why JobPilot AI?</h3>
            <ul className="mt-4 space-y-3 text-sm text-gray-700">
              <li className="flex gap-2 items-start"><span className="mt-1 h-2 w-2 rounded-full bg-primary-500" /> Proven ATS integrations and auto-apply flows</li>
              <li className="flex gap-2 items-start"><span className="mt-1 h-2 w-2 rounded-full bg-primary-500" /> Privacy-first: you control your data with export and delete</li>
              <li className="flex gap-2 items-start"><span className="mt-1 h-2 w-2 rounded-full bg-primary-500" /> Transparent usage, costs, and limits</li>
            </ul>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer id="about" className="border-t py-8 text-center text-sm text-gray-600"> 
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div>© {new Date().getFullYear()} JobPilot AI — Built for modern job seekers.</div>
          <div className="mt-2">
            <Link to="/privacy" className="hover:text-gray-900">Privacy</Link>
            <span className="mx-2">·</span>
            <Link to="/terms" className="hover:text-gray-900">Terms</Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
