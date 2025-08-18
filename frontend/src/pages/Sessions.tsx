import { useEffect, useState } from 'react'
import { api } from '../lib/api'

interface Sess {
  id: number
  token_id: string
  device?: string
  ip_address?: string
  user_agent?: string
  is_active: boolean
  created_at?: string
  last_seen_at?: string
}

export default function Sessions() {
  const [items, setItems] = useState<Sess[]>([])
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const { data } = await api.get('/sessions?limit=100')
      setItems(data || [])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const revoke = async (id: number) => {
    await api.post(`/sessions/${id}/revoke`)
    await load()
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-semibold text-gray-900">Sessions & Devices</h1>
      </div>
      {loading ? (
        <div className="text-gray-500">Loading…</div>
      ) : (
        <div className="bg-white rounded-md shadow divide-y">
          {items.length === 0 ? (
            <div className="p-4 text-gray-500">No sessions</div>
          ) : items.map((s) => (
            <div key={s.id} className="p-4 text-sm flex items-center justify-between">
              <div>
                <div className="font-medium">{s.device || (s.user_agent ? s.user_agent.slice(0,80) : 'Unknown device')}</div>
                <div className="text-gray-500">IP {s.ip_address || 'n/a'} · Created {s.created_at ? new Date(s.created_at).toLocaleString() : 'n/a'} · Last seen {s.last_seen_at ? new Date(s.last_seen_at).toLocaleString() : 'n/a'}</div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`px-2 py-1 rounded text-xs ${s.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>{s.is_active ? 'Active' : 'Revoked'}</span>
                {s.is_active && (
                  <button onClick={() => revoke(s.id)} className="btn btn-secondary">Revoke</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
