import { useQuery } from 'react-query'
import { Link } from 'react-router-dom'
import { api } from '../lib/api'
import { motion } from 'framer-motion'
import {
  BriefcaseIcon,
  DocumentTextIcon,
  MagnifyingGlassIcon,
  ChartBarIcon,
  PlusIcon,
  ArrowTrendingUpIcon,
  ClockIcon,
  CheckCircleIcon,
  XCircleIcon,
  EyeIcon,
  SparklesIcon,
} from '@heroicons/react/24/outline'

interface DashboardStats {
  totalJobs: number
  totalApplications: number
  activeSearches: number
  successRate: number
}

export default function Dashboard() {
  const { data: stats, isLoading } = useQuery<DashboardStats>(
    'dashboard-stats',
    async () => {
      return {
        totalJobs: 247,
        totalApplications: 89,
        activeSearches: 5,
        successRate: 34,
      }
    }
  )

  const { data: usage } = useQuery<any>(['usage-mini'], async () => {
    try {
      const { data } = await api.get('/usage/summary')
      return data
    } catch {
      return null
    }
  })

  const { data: tstats } = useQuery<any>(['telemetry-stats'], async () => {
    try {
      const { data } = await api.get('/telemetry/stats?days=14')
      return data
    } catch {
      return null
    }
  })

  const recentApplications = [
    {
      id: 1,
      company: 'Google',
      position: 'Senior Software Engineer',
      status: 'interview',
      date: '2 days ago',
      logo: 'G',
    },
    {
      id: 2,
      company: 'Meta',
      position: 'Product Manager',
      status: 'pending',
      date: '3 days ago',
      logo: 'M',
    },
    {
      id: 3,
      company: 'Amazon',
      position: 'Full Stack Developer',
      status: 'rejected',
      date: '5 days ago',
      logo: 'A',
    },
    {
      id: 4,
      company: 'Microsoft',
      position: 'Cloud Solutions Architect',
      status: 'pending',
      date: '1 week ago',
      logo: 'M',
    },
  ]

  const cards = [
    {
      name: 'Total Jobs Found',
      value: stats?.totalJobs || 0,
      icon: BriefcaseIcon,
      gradient: 'from-orange-600 to-orange-500',
      change: '+12%',
      positive: true,
    },
    {
      name: 'Applications Sent',
      value: stats?.totalApplications || 0,
      icon: DocumentTextIcon,
      gradient: 'from-green-500 to-emerald-500',
      change: '+23%',
      positive: true,
    },
    {
      name: 'Active Searches',
      value: stats?.activeSearches || 0,
      icon: MagnifyingGlassIcon,
      gradient: 'from-amber-500 to-yellow-500',
      change: '+2',
      positive: true,
    },
    {
      name: 'Response Rate',
      value: `${stats?.successRate || 0}%`,
      icon: ChartBarIcon,
      gradient: 'from-blue-500 to-cyan-500',
      change: '+8%',
      positive: true,
    },
  ]

  const quickActions = [
    {
      title: 'Create New Search',
      description: 'Set up automated job search',
      icon: MagnifyingGlassIcon,
      link: '/app/searches',
      color: 'from-amber-500 to-yellow-500',
    },
    {
      title: 'View Applications',
      description: 'Track your applications',
      icon: DocumentTextIcon,
      link: '/app/applications',
      color: 'from-orange-600 to-orange-500',
    },
    {
      title: 'Browse Jobs',
      description: 'Explore matched opportunities',
      icon: BriefcaseIcon,
      link: '/app/jobs',
      color: 'from-green-500 to-emerald-500',
    },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'interview':
        return 'bg-green-500/10 text-green-400 border border-green-500/20'
      case 'pending':
        return 'bg-orange-500/10 text-orange-400 border border-orange-500/20'
      case 'rejected':
        return 'bg-red-500/10 text-red-400 border border-red-500/20'
      default:
        return 'bg-slate-500/10 text-slate-400 border border-slate-500/20'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'interview':
        return CheckCircleIcon
      case 'pending':
        return ClockIcon
      case 'rejected':
        return XCircleIcon
      default:
        return EyeIcon
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="flex flex-col items-center gap-4">
          <div className="relative w-16 h-16">
            <div className="absolute inset-0 border-4 border-orange-500/20 rounded-full" />
            <div className="absolute inset-0 border-4 border-orange-500 rounded-full border-t-transparent animate-spin" />
          </div>
          <p className="text-slate-400 font-medium">Loading your dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-8 pb-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-white mb-2">Welcome back! 👋</h1>
          <p className="text-slate-400 text-lg">Here's what's happening with your job search today</p>
        </div>
        <Link
          to="/app/searches"
          className="btn-primary flex items-center gap-2"
        >
          <PlusIcon className="w-5 h-5" />
          New Search
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map((card, idx) => (
          <motion.div
            key={card.name}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            className="relative overflow-hidden bg-slate-900/50 backdrop-blur-sm rounded-2xl border border-slate-800/50 p-6 hover:border-orange-500/30 hover:shadow-xl hover:shadow-orange-500/5 transition-all duration-300"
          >
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-sm font-medium text-slate-400 mb-2">{card.name}</p>
                <p className="text-4xl font-bold text-white mb-3">{card.value}</p>
                <div className="flex items-center gap-1.5">
                  <ArrowTrendingUpIcon className="w-4 h-4 text-green-400" />
                  <span className="text-sm font-semibold text-green-400">{card.change}</span>
                  <span className="text-sm text-slate-500">vs last week</span>
                </div>
              </div>
              <div className={`p-3.5 rounded-xl bg-gradient-to-br ${card.gradient} shadow-lg`}>
                <card.icon className="w-6 h-6 text-white" />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="card p-8">
        <div className="flex items-center gap-2 mb-6">
          <SparklesIcon className="w-6 h-6 text-orange-400" />
          <h2 className="text-2xl font-bold text-white">Quick Actions</h2>
        </div>
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
          {quickActions.map((action, idx) => (
            <motion.div
              key={action.title}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: idx * 0.1 }}
            >
              <Link
                to={action.link}
                className="group flex flex-col p-6 border-2 border-slate-800/50 rounded-xl hover:border-orange-500/50 hover:bg-slate-800/30 transition-all duration-300"
              >
                <div className={`w-14 h-14 bg-gradient-to-br ${action.color} rounded-xl flex items-center justify-center mb-4 group-hover:scale-110 transition-transform shadow-lg`}>
                  <action.icon className="w-7 h-7 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">
                  {action.title}
                </h3>
                <p className="text-sm text-slate-400">
                  {action.description}
                </p>
              </Link>
            </motion.div>
          ))}
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Recent Applications */}
        <div className="card p-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-white">Recent Applications</h2>
            <Link to="/app/applications" className="text-sm text-orange-400 hover:text-orange-300 font-semibold transition">
              View all →
            </Link>
          </div>
          <div className="space-y-4">
            {recentApplications.map((app, idx) => {
              const StatusIcon = getStatusIcon(app.status)
              return (
                <motion.div
                  key={app.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: idx * 0.1 }}
                  className="flex items-center gap-4 p-5 border border-slate-800/50 rounded-xl hover:border-orange-500/30 hover:bg-slate-800/30 transition-all duration-300"
                >
                  <div className="w-12 h-12 bg-gradient-to-br from-orange-600 to-orange-500 rounded-xl flex items-center justify-center text-white font-bold text-lg flex-shrink-0 shadow-lg">
                    {app.logo}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-white truncate">{app.company}</h3>
                    <p className="text-sm text-slate-400 truncate">{app.position}</p>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold ${getStatusColor(app.status)}`}>
                      <StatusIcon className="w-3.5 h-3.5" />
                      {app.status}
                    </span>
                    <span className="text-xs text-slate-500">{app.date}</span>
                  </div>
                </motion.div>
              )
            })}
          </div>
        </div>

        {/* Activity Chart */}
        <div className="card p-8">
          <h2 className="text-2xl font-bold text-white mb-6">Application Activity</h2>
          {usage?.history?.length ? (
            <div className="space-y-6">
              <div className="h-52 flex items-end justify-between gap-2.5">
                {usage.history.slice(-7).map((d: any, idx: number) => {
                  const height = Math.max(10, Math.min(100, (d.applied || 0) * 15))
                  return (
                    <div key={d.date} className="flex-1 flex flex-col items-center gap-3">
                      <div className="w-full relative group">
                        <div
                          className="w-full bg-gradient-to-t from-orange-600 to-orange-500 rounded-t-xl transition-all hover:from-orange-500 hover:to-amber-500 shadow-lg shadow-orange-500/20"
                          style={{ height: `${height}px` }}
                        >
                          <div className="absolute -top-10 left-1/2 transform -translate-x-1/2 bg-slate-800 text-white text-xs px-3 py-1.5 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap border border-slate-700 shadow-xl">
                            {d.applied || 0} apps
                          </div>
                        </div>
                      </div>
                      <span className="text-xs text-slate-500 font-medium">
                        {new Date(d.date).toLocaleDateString(undefined, { weekday: 'short' })}
                      </span>
                    </div>
                  )
                })}
              </div>
              <div className="grid grid-cols-3 gap-4 pt-6 border-t border-slate-800">
                <div className="text-center">
                  <p className="text-sm text-slate-400 mb-1.5">AI Tokens</p>
                  <p className="text-3xl font-bold text-white">{usage?.usage?.ai_tokens_today || 0}</p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-slate-400 mb-1.5">Emails Sent</p>
                  <p className="text-3xl font-bold text-white">{usage?.usage?.emails_today || 0}</p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-slate-400 mb-1.5">Jobs Fetched</p>
                  <p className="text-3xl font-bold text-white">{usage?.usage?.fetches_today || 0}</p>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-16">
              <div className="w-20 h-20 bg-slate-800/50 rounded-2xl flex items-center justify-center mx-auto mb-5">
                <ChartBarIcon className="w-10 h-10 text-slate-600" />
              </div>
              <p className="text-white font-semibold mb-2 text-lg">No activity yet</p>
              <p className="text-sm text-slate-400 mb-6">Create a search to start tracking applications</p>
              <Link to="/app/searches" className="btn-primary inline-flex items-center gap-2">
                <PlusIcon className="w-4 h-4" />
                Create Search
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Usage Statistics (14 days) */}
      {tstats?.series?.length && (
        <div className="card p-8">
          <h2 className="text-2xl font-bold text-white mb-6">Usage Overview (14 days)</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-semibold text-slate-300">AI Tokens</h3>
                <span className="text-xs text-slate-500">Total: {tstats.series.reduce((sum: number, d: any) => sum + (d.tokens || 0), 0).toLocaleString()}</span>
              </div>
              <div className="h-36 flex items-end justify-between gap-1.5">
                {tstats.series.map((d: any, idx: number) => {
                  const height = Math.max(5, Math.min(100, (d.tokens || 0) / 100))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-blue-500 to-cyan-500 rounded-t-lg hover:from-blue-400 hover:to-cyan-400 transition-colors shadow-lg shadow-blue-500/20"
                      style={{ height: `${height}%` }}
                      title={`${d.tokens || 0} tokens`}
                    />
                  )
                })}
              </div>
            </div>
            <div>
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-semibold text-slate-300">Emails Sent</h3>
                <span className="text-xs text-slate-500">Total: {tstats.series.reduce((sum: number, d: any) => sum + (d.emails || 0), 0)}</span>
              </div>
              <div className="h-36 flex items-end justify-between gap-1.5">
                {tstats.series.map((d: any) => {
                  const height = Math.max(5, Math.min(100, (d.emails || 0) * 10))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-green-500 to-emerald-500 rounded-t-lg hover:from-green-400 hover:to-emerald-400 transition-colors shadow-lg shadow-green-500/20"
                      style={{ height: `${height}%` }}
                      title={`${d.emails || 0} emails`}
                    />
                  )
                })}
              </div>
            </div>
            <div>
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-semibold text-slate-300">LLM Cost (USD)</h3>
                <span className="text-xs text-slate-500">Total: ${tstats.series.reduce((sum: number, d: any) => sum + (d.cost || 0), 0).toFixed(2)}</span>
              </div>
              <div className="h-36 flex items-end justify-between gap-1.5">
                {tstats.series.map((d: any) => {
                  const height = Math.max(5, Math.min(100, (d.cost || 0) * 20))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-orange-600 to-amber-500 rounded-t-lg hover:from-orange-500 hover:to-amber-400 transition-colors shadow-lg shadow-orange-500/20"
                      style={{ height: `${height}%` }}
                      title={`$${(d.cost || 0).toFixed(2)}`}
                    />
                  )
                })}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
