import { useEffect, useState } from 'react'
import { api } from '../lib/api'

interface EventItem {
  id: number
  event_type: string
  event_level: string
  event_source: string
  event_message?: string
  created_at: string
  event_data?: string
}

export default function Audit() {
  const [items, setItems] = useState<EventItem[]>([])
  const [loading, setLoading] = useState(true)
  const [type, setType] = useState<string>('')
  const [source, setSource] = useState<string>('')
  const [start, setStart] = useState<string>('')
  const [end, setEnd] = useState<string>('')
  const [skip, setSkip] = useState<number>(0)
  const [limit, setLimit] = useState<number>(50)

  useEffect(() => {
    let mounted = true
    const load = async () => {
      setLoading(true)
      try {
        const params = new URLSearchParams()
        if (type) params.set('event_type', type)
        if (source) params.set('event_source', source)
        if (start) params.set('start', start)
        if (end) params.set('end', end)
        params.set('limit', String(limit))
        params.set('skip', String(skip))
        const { data } = await api.get(`/telemetry/events?${params.toString()}`)
        if (mounted) setItems(data || [])
      } finally {
        if (mounted) setLoading(false)
      }
    }
    load()
    return () => { mounted = false }
  }, [type, source, start, end, skip, limit])

  return (
    <div>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between mb-4">
        <h1 className="text-2xl font-semibold text-gray-900">Audit Log</h1>
        <div className="flex flex-wrap gap-2">
          <select value={type} onChange={(e) => { setSkip(0); setType(e.target.value) }} className="input-field w-48">
            <option value="">All types</option>
            <option value="job_fetch_started">Job fetch started</option>
            <option value="job_fetch_completed">Job fetch completed</option>
            <option value="job_fetch_error">Job fetch error</option>
            <option value="application_submitted">Application submitted</option>
            <option value="application_submit_failed">Application submit failed</option>
            <option value="email_sent">Email sent</option>
          </select>
          <input type="text" placeholder="Source (e.g., apply_agent)" value={source} onChange={(e)=>{ setSkip(0); setSource(e.target.value)}} className="input-field w-48" />
          <input type="datetime-local" value={start} onChange={(e)=>{ setSkip(0); setStart(e.target.value)}} className="input-field" />
          <input type="datetime-local" value={end} onChange={(e)=>{ setSkip(0); setEnd(e.target.value)}} className="input-field" />
        </div>
      </div>
      {loading ? (
        <div className="text-gray-500">Loading…</div>
      ) : (
  <div className="bg-white rounded-md shadow divide-y">
          {items.length === 0 ? (
            <div className="p-4 text-gray-500">No events</div>
          ) : (
            items.map((ev) => (
              <div key={ev.id} className="p-4 text-sm">
                <div className="flex items-center justify-between">
                  <div>
                    <span className="font-medium">{ev.event_type}</span>
                    <span className="ml-2 text-gray-500">from {ev.event_source}</span>
                  </div>
                  <div className="text-gray-400">{new Date(ev.created_at).toLocaleString()}</div>
                </div>
                {ev.event_message && (
                  <div className="mt-1 text-gray-700">{ev.event_message}</div>
                )}
                {ev.event_data && (
                  <pre className="mt-2 text-xs bg-gray-50 p-2 rounded overflow-x-auto">{ev.event_data}</pre>
                )}
              </div>
            ))
          )}
        </div>
      )}
      <div className="flex items-center justify-between mt-4">
        <div className="text-sm text-gray-500">Showing {items.length} events</div>
        <div className="flex gap-2">
          <button disabled={skip===0} onClick={()=> setSkip(Math.max(0, skip - limit))} className="btn btn-secondary disabled:opacity-50">Prev</button>
          <button disabled={items.length < limit} onClick={()=> setSkip(skip + limit)} className="btn btn-secondary disabled:opacity-50">Next</button>
        </div>
      </div>
    </div>
  )
}
