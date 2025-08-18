import { useQuery } from 'react-query'
import { api } from '../lib/api'
import {
  BriefcaseIcon,
  DocumentTextIcon,
  MagnifyingGlassIcon,
  ChartBarIcon,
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
      // TODO: Replace with actual API call when backend is ready
      return {
        totalJobs: 0,
        totalApplications: 0,
        activeSearches: 0,
        successRate: 0,
      }
    }
  )

  const { data: usage } = useQuery<any>(['usage-mini'], async () => {
    const { data } = await api.get('/usage/summary')
    return data
  })

  const { data: tstats } = useQuery<any>(['telemetry-stats'], async () => {
    const { data } = await api.get('/telemetry/stats?days=14')
    return data
  })

  const cards = [
    {
      name: 'Total Jobs',
      value: stats?.totalJobs || 0,
      icon: BriefcaseIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Applications',
      value: stats?.totalApplications || 0,
      icon: DocumentTextIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Active Searches',
      value: stats?.activeSearches || 0,
      icon: MagnifyingGlassIcon,
      color: 'bg-purple-500',
    },
    {
      name: 'Success Rate',
      value: `${stats?.successRate || 0}%`,
      icon: ChartBarIcon,
      color: 'bg-yellow-500',
    },
  ]

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">Welcome to your job application automation platform</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map((card) => (
          <div key={card.name} className="card">
            <div className="flex items-center">
              <div className={`flex-shrink-0 p-3 rounded-lg ${card.color}`}>
                <card.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{card.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{card.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <button className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <MagnifyingGlassIcon className="h-5 w-5 text-primary-600 mr-3" />
            <span className="text-sm font-medium text-gray-900">Create New Search</span>
          </button>
          <button className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <DocumentTextIcon className="h-5 w-5 text-primary-600 mr-3" />
            <span className="text-sm font-medium text-gray-900">View Applications</span>
          </button>
          <button className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <BriefcaseIcon className="h-5 w-5 text-primary-600 mr-3" />
            <span className="text-sm font-medium text-gray-900">Browse Jobs</span>
          </button>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Recent Activity</h2>
        {usage?.history?.length ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">Applications (7 days)</h3>
              <div className="grid grid-cols-7 gap-2 items-end h-24">
                {usage.history.slice(-7).map((d: any) => (
                  <div key={d.date} className="flex flex-col items-center gap-1">
                    <div className="w-6 bg-primary-500 rounded" style={{height: `${Math.min(100, (d.applied||0) * 10)}%`}}></div>
                    <span className="text-[10px] text-gray-500">{new Date(d.date).toLocaleDateString(undefined,{ weekday:'short'})}</span>
                  </div>
                ))}
              </div>
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">Today</h3>
              <ul className="text-sm text-gray-700 space-y-1">
                <li>AI tokens: <span className="font-medium">{usage?.usage?.ai_tokens_today||0}</span></li>
                <li>Emails: <span className="font-medium">{usage?.usage?.emails_today||0}</span></li>
                <li>Job fetches: <span className="font-medium">{usage?.usage?.fetches_today||0}</span></li>
              </ul>
            </div>
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <p>No recent activity to display</p>
            <p className="text-sm">Start by creating a saved search or browsing jobs</p>
          </div>
        )}
      </div>

      {/* Tokens, Emails, and Cost (14 days) */}
      <div className="card">
        <h2 className="text-lg font-medium text-gray-900 mb-4">Usage (last 14 days)</h2>
        {tstats?.series?.length ? (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">AI Tokens</h3>
              <div className="grid grid-cols-14 gap-1 items-end h-28">
                {tstats.series.map((d: any) => (
                  <div key={d.date} className="flex flex-col items-center gap-1">
                    <div className="w-3 bg-blue-500/70 rounded" style={{height: `${Math.min(100, (d.tokens||0) / 1000)}%`}}></div>
                  </div>
                ))}
              </div>
              <div className="mt-1 text-xs text-gray-500">Scaled at 1000 tokens = 1%</div>
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">Emails</h3>
              <div className="grid grid-cols-14 gap-1 items-end h-28">
                {tstats.series.map((d: any) => (
                  <div key={d.date} className="flex flex-col items-center gap-1">
                    <div className="w-3 bg-green-500/70 rounded" style={{height: `${Math.min(100, (d.emails||0) * 10)}%`}}></div>
                  </div>
                ))}
              </div>
              <div className="mt-1 text-xs text-gray-500">Scaled at 1 email = 10%</div>
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2">LLM Cost (USD)</h3>
              <div className="grid grid-cols-14 gap-1 items-end h-28">
                {tstats.series.map((d: any) => (
                  <div key={d.date} className="flex flex-col items-center gap-1">
                    <div className="w-3 bg-purple-500/70 rounded" style={{height: `${Math.min(100, (d.cost||0) * 20)}%`}}></div>
                  </div>
                ))}
              </div>
              <div className="mt-1 text-xs text-gray-500">Scaled at $5 = 100%</div>
            </div>
          </div>
        ) : (
          <div className="text-gray-500">No usage yet</div>
        )}
      </div>
    </div>
  )
}
