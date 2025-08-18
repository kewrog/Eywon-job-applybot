import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

export default function Usage() {
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const res = await api.get('/usage/summary')
      setData(res.data)
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Failed to load usage')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  if (!data) return (
    <div className="card">{loading ? 'Loading…' : 'No data'}</div>
  )
  const limits = data.limits || {}
  const usage = data.usage || {}
  const history = data.history || [] // optional: array of { date, applied, tokens }

  const Item = ({label, used, limit}: any) => (
    <div className="space-y-1">
      <div className="flex justify-between text-sm">
        <span className="text-gray-700">{label}</span>
        <span className="text-gray-900 font-medium">{used} / {limit}</span>
      </div>
      <div className="h-2 w-full bg-gray-200 rounded">
        <div className="h-2 bg-primary-500 rounded" style={{width: `${Math.min(100, (used/Math.max(1, limit))*100)}%`}}></div>
      </div>
    </div>
  )

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Usage</h1>
        <p className="text-gray-600">Plan: <span className="font-medium">{data.plan}</span></p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="card space-y-4">
          <h2 className="text-lg font-semibold">Daily Quotas</h2>
          <Item label="AI tokens" used={usage.ai_tokens_today||0} limit={limits.ai_tokens||0} />
          <Item label="Emails" used={usage.emails_today||0} limit={limits.emails_per_day||0} />
          <Item label="Job fetches" used={usage.fetches_today||0} limit={limits.jobs_per_day||0} />
        </div>
        {history.length > 0 && (
          <div className="card">
            <h2 className="text-lg font-semibold mb-3">Last 7 days</h2>
            <div className="grid grid-cols-7 gap-2 items-end h-24">
              {history.slice(-7).map((d: any) => (
                <div key={d.date} className="flex flex-col items-center gap-1">
                  <div className="w-6 bg-primary-500 rounded" style={{height: `${Math.min(100, (d.applied||0) * 10)}%`}}></div>
                  <span className="text-[10px] text-gray-500">{new Date(d.date).toLocaleDateString(undefined,{ weekday:'short'})}</span>
                </div>
              ))}
            </div>
            <p className="mt-2 text-xs text-gray-500">Bar height ~ apps/day</p>
          </div>
        )}
      </div>
    </div>
  )
}
