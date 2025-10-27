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
      gradient: 'from-blue-500 to-cyan-500',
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
      gradient: 'from-purple-500 to-pink-500',
      change: '+2',
      positive: true,
    },
    {
      name: 'Response Rate',
      value: `${stats?.successRate || 0}%`,
      icon: ChartBarIcon,
      gradient: 'from-amber-500 to-orange-500',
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
      color: 'from-purple-500 to-pink-500',
    },
    {
      title: 'View Applications',
      description: 'Track your applications',
      icon: DocumentTextIcon,
      link: '/app/applications',
      color: 'from-blue-500 to-cyan-500',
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
        return 'bg-green-100 text-green-800'
      case 'pending':
        return 'bg-yellow-100 text-yellow-800'
      case 'rejected':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-gray-100 text-gray-800'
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
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-indigo-600"></div>
          <p className="text-gray-600">Loading your dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Welcome back! 👋</h1>
          <p className="text-gray-600 mt-1">Here's what's happening with your job search today</p>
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
            className="relative overflow-hidden bg-white rounded-2xl shadow-sm border border-gray-200 p-6 hover:shadow-lg transition-shadow"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600 mb-1">{card.name}</p>
                <p className="text-3xl font-bold text-gray-900">{card.value}</p>
                <div className="flex items-center gap-1 mt-2">
                  <ArrowTrendingUpIcon className="w-4 h-4 text-green-600" />
                  <span className="text-sm font-medium text-green-600">{card.change}</span>
                  <span className="text-sm text-gray-500">vs last week</span>
                </div>
              </div>
              <div className={`p-3 rounded-xl bg-gradient-to-br ${card.gradient}`}>
                <card.icon className="w-6 h-6 text-white" />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          {quickActions.map((action, idx) => (
            <motion.div
              key={action.title}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: idx * 0.1 }}
            >
              <Link
                to={action.link}
                className="group flex flex-col p-6 border-2 border-gray-200 rounded-xl hover:border-indigo-300 hover:shadow-md transition-all duration-300"
              >
                <div className={`w-12 h-12 bg-gradient-to-br ${action.color} rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <action.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-1">
                  {action.title}
                </h3>
                <p className="text-sm text-gray-600">
                  {action.description}
                </p>
              </Link>
            </motion.div>
          ))}
        </div>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Recent Applications */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold text-gray-900">Recent Applications</h2>
            <Link to="/app/applications" className="text-sm text-indigo-600 hover:text-indigo-700 font-medium">
              View all
            </Link>
          </div>
          <div className="space-y-4">
            {recentApplications.map((app) => {
              const StatusIcon = getStatusIcon(app.status)
              return (
                <div
                  key={app.id}
                  className="flex items-center gap-4 p-4 border border-gray-200 rounded-xl hover:border-indigo-200 hover:bg-indigo-50/50 transition-all"
                >
                  <div className="w-12 h-12 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
                    {app.logo}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="font-semibold text-gray-900 truncate">{app.company}</h3>
                    <p className="text-sm text-gray-600 truncate">{app.position}</p>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(app.status)}`}>
                      <StatusIcon className="w-3.5 h-3.5" />
                      {app.status}
                    </span>
                    <span className="text-xs text-gray-500">{app.date}</span>
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* Activity Chart */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Application Activity</h2>
          {usage?.history?.length ? (
            <div className="space-y-6">
              <div className="h-48 flex items-end justify-between gap-2">
                {usage.history.slice(-7).map((d: any, idx: number) => {
                  const height = Math.max(10, Math.min(100, (d.applied || 0) * 15))
                  return (
                    <div key={d.date} className="flex-1 flex flex-col items-center gap-2">
                      <div className="w-full relative group">
                        <div
                          className="w-full bg-gradient-to-t from-indigo-600 to-purple-600 rounded-t-lg transition-all hover:from-indigo-700 hover:to-purple-700"
                          style={{ height: `${height}px` }}
                        >
                          <div className="absolute -top-8 left-1/2 transform -translate-x-1/2 bg-gray-900 text-white text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap">
                            {d.applied || 0} apps
                          </div>
                        </div>
                      </div>
                      <span className="text-xs text-gray-600 font-medium">
                        {new Date(d.date).toLocaleDateString(undefined, { weekday: 'short' })}
                      </span>
                    </div>
                  )
                })}
              </div>
              <div className="grid grid-cols-3 gap-4 pt-4 border-t">
                <div>
                  <p className="text-sm text-gray-600 mb-1">AI Tokens</p>
                  <p className="text-2xl font-bold text-gray-900">{usage?.usage?.ai_tokens_today || 0}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Emails Sent</p>
                  <p className="text-2xl font-bold text-gray-900">{usage?.usage?.emails_today || 0}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600 mb-1">Jobs Fetched</p>
                  <p className="text-2xl font-bold text-gray-900">{usage?.usage?.fetches_today || 0}</p>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-12">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <ChartBarIcon className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-gray-600 font-medium mb-1">No activity yet</p>
              <p className="text-sm text-gray-500 mb-4">Create a search to start tracking applications</p>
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
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Usage Overview (14 days)</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div>
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-medium text-gray-700">AI Tokens</h3>
                <span className="text-sm text-gray-500">Total: {tstats.series.reduce((sum: number, d: any) => sum + (d.tokens || 0), 0).toLocaleString()}</span>
              </div>
              <div className="h-32 flex items-end justify-between gap-1">
                {tstats.series.map((d: any) => {
                  const height = Math.max(5, Math.min(100, (d.tokens || 0) / 100))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-blue-500 to-cyan-500 rounded-t hover:from-blue-600 hover:to-cyan-600 transition-colors"
                      style={{ height: `${height}%` }}
                      title={`${d.tokens || 0} tokens`}
                    />
                  )
                })}
              </div>
            </div>
            <div>
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-medium text-gray-700">Emails Sent</h3>
                <span className="text-sm text-gray-500">Total: {tstats.series.reduce((sum: number, d: any) => sum + (d.emails || 0), 0)}</span>
              </div>
              <div className="h-32 flex items-end justify-between gap-1">
                {tstats.series.map((d: any) => {
                  const height = Math.max(5, Math.min(100, (d.emails || 0) * 10))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-green-500 to-emerald-500 rounded-t hover:from-green-600 hover:to-emerald-600 transition-colors"
                      style={{ height: `${height}%` }}
                      title={`${d.emails || 0} emails`}
                    />
                  )
                })}
              </div>
            </div>
            <div>
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-sm font-medium text-gray-700">LLM Cost (USD)</h3>
                <span className="text-sm text-gray-500">Total: ${tstats.series.reduce((sum: number, d: any) => sum + (d.cost || 0), 0).toFixed(2)}</span>
              </div>
              <div className="h-32 flex items-end justify-between gap-1">
                {tstats.series.map((d: any) => {
                  const height = Math.max(5, Math.min(100, (d.cost || 0) * 20))
                  return (
                    <div
                      key={d.date}
                      className="flex-1 bg-gradient-to-t from-purple-500 to-pink-500 rounded-t hover:from-purple-600 hover:to-pink-600 transition-colors"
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
