import { useEffect, useMemo, useState } from 'react'
import { api } from '../lib/api'

type ProviderConnection = {
  id: number
  provider_name: string
  account_label: string
  is_active: boolean
}

type ProviderPolicy = {
  id: number
  connection_id: number
  policy_type: string
  policy_json: Record<string, any>
}

export default function Providers() {
  const [connections, setConnections] = useState<ProviderConnection[]>([])
  const [policies, setPolicies] = useState<ProviderPolicy[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const [newConn, setNewConn] = useState({
    provider_name: 'openai',
    account_label: '',
    api_key: '',
  })

  const [newPolicy, setNewPolicy] = useState({
    connection_id: 0,
    policy_type: 'usage_limit',
    policy_json: '{"daily_tokens": 100000}',
  })

  const selectedConn = useMemo(
    () => connections.find((c) => c.id === newPolicy.connection_id) || null,
    [connections, newPolicy.connection_id]
  )

  async function loadAll(connIdForPolicies?: number) {
    setLoading(true)
    setError(null)
    try {
      const [connRes, polRes] = await Promise.all([
        api.get<ProviderConnection[]>('/providers/'),
        api.get<ProviderPolicy[]>(
          '/providers/policies',
          connIdForPolicies || connIdForPolicies === 0
            ? { params: { connection_id: connIdForPolicies } }
            : undefined as any
        ),
      ])
      setConnections(connRes.data)
      setPolicies(polRes.data)
      if (!newPolicy.connection_id && connRes.data[0]) {
        setNewPolicy((p) => ({ ...p, connection_id: connRes.data[0].id }))
      }
    } catch (e: any) {
      setError(e?.message || 'Failed to load providers')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadAll()
  }, [])

  async function createConnection(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    try {
      const body = {
        provider_name: newConn.provider_name,
        account_label: newConn.account_label,
        credentials: { api_key: newConn.api_key },
      }
      const res = await api.post<ProviderConnection>('/providers/', body)
      setConnections((prev) => [res.data, ...prev])
      if (!newPolicy.connection_id) {
        setNewPolicy((p) => ({ ...p, connection_id: res.data.id }))
      }
      setNewConn({ provider_name: 'openai', account_label: '', api_key: '' })
    } catch (e: any) {
      setError(e?.message || 'Failed to create connection')
    }
  }

  async function testConnection(id: number) {
    setError(null)
    try {
      const res = await api.post('/providers/test', null, { params: { connection_id: id } })
      alert(`Test OK for ${res.data.provider}`)
    } catch (e: any) {
      setError(e?.message || 'Test failed')
    }
  }

  async function updateConnection(id: number, patch: Partial<{ account_label: string; is_active: boolean; credentials: any }>) {
    setError(null)
    try {
      const res = await api.patch<ProviderConnection>(`/providers/${id}`, patch)
      setConnections((prev) => prev.map((c) => (c.id === id ? res.data : c)))
    } catch (e: any) {
      setError(e?.message || 'Update failed')
    }
  }

  async function deleteConnection(id: number) {
    setError(null)
    try {
      await api.delete(`/providers/${id}`)
      setConnections((prev) => prev.filter((c) => c.id !== id))
      // Also refresh policies if they belonged to this connection
      setPolicies((prev) => prev.filter((p) => p.connection_id !== id))
    } catch (e: any) {
      setError(e?.message || 'Delete failed')
    }
  }

  async function deletePolicy(id: number) {
    setError(null)
    try {
      await api.delete(`/providers/policies/${id}`)
      setPolicies((prev) => prev.filter((p) => p.id !== id))
    } catch (e: any) {
      setError(e?.message || 'Delete failed')
    }
  }

  async function createPolicy(e: React.FormEvent) {
    e.preventDefault()
    setError(null)
    try {
      let parsed: any = {}
      try {
        parsed = JSON.parse(newPolicy.policy_json)
      } catch (err) {
        setError('policy_json must be valid JSON')
        return
      }
      const body = {
        connection_id: newPolicy.connection_id,
        policy_type: newPolicy.policy_type,
        policy_json: parsed,
      }
      const res = await api.post<ProviderPolicy>('/providers/policies', body)
      setPolicies((prev) => [res.data, ...prev])
    } catch (e: any) {
      setError(e?.message || 'Failed to create policy')
    }
  }

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-xl font-semibold text-gray-800">Providers</h2>
        <p className="text-sm text-gray-500">Manage API connections and usage policies.</p>
      </div>

      {error && (
        <div className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>
      )}

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
        {/* Connections */}
        <div className="space-y-4">
          <div className="rounded-lg border bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-medium">Add Connection</h3>
            <form className="space-y-3" onSubmit={createConnection}>
              <div>
                <label className="block text-xs text-gray-600">Provider</label>
                <select
                  className="mt-1 w-full rounded border px-2 py-1"
                  value={newConn.provider_name}
                  onChange={(e) => setNewConn((s) => ({ ...s, provider_name: e.target.value }))}
                >
                  <option value="openai">OpenAI</option>
                  <option value="anthropic">Anthropic</option>
                  <option value="ollama">Ollama</option>
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-600">Account label</label>
                <input
                  className="mt-1 w-full rounded border px-2 py-1"
                  value={newConn.account_label}
                  onChange={(e) => setNewConn((s) => ({ ...s, account_label: e.target.value }))}
                  placeholder="e.g. main-openai"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-600">API key</label>
                <input
                  className="mt-1 w-full rounded border px-2 py-1"
                  value={newConn.api_key}
                  onChange={(e) => setNewConn((s) => ({ ...s, api_key: e.target.value }))}
                  placeholder="sk-..."
                  required
                />
              </div>
              <button
                type="submit"
                className="rounded bg-primary-600 px-3 py-1.5 text-sm text-white hover:bg-primary-700"
                disabled={loading}
              >
                Create
              </button>
            </form>
          </div>

          <div className="rounded-lg border bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-medium">Connections</h3>
            <div className="space-y-2">
              {connections.map((c) => (
                <div key={c.id} className="flex items-center justify-between rounded border px-3 py-2">
                  <div>
                    <div className="font-medium">{c.account_label}</div>
                    <div className="text-xs text-gray-500">{c.provider_name}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`rounded px-2 py-0.5 text-xs ${c.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'}`}>
                      {c.is_active ? 'Active' : 'Inactive'}
                    </span>
                    <button
                      className="rounded border px-2 py-1 text-xs hover:bg-gray-50"
                      onClick={() => {
                        const label = prompt('Edit account label', c.account_label || '')
                        if (label !== null) updateConnection(c.id, { account_label: label })
                      }}
                    >
                      Edit
                    </button>
                    <button
                      className="rounded border px-2 py-1 text-xs hover:bg-gray-50"
                      onClick={() => updateConnection(c.id, { is_active: !c.is_active })}
                    >
                      {c.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                    <button
                      className="rounded border px-2 py-1 text-xs text-red-700 hover:bg-red-50"
                      onClick={() => { if (confirm('Delete connection and its policies?')) deleteConnection(c.id) }}
                    >
                      Delete
                    </button>
                    <button
                      className="rounded bg-gray-800 px-2 py-1 text-xs text-white hover:bg-gray-900"
                      onClick={() => testConnection(c.id)}
                    >
                      Test
                    </button>
                  </div>
                </div>
              ))}
              {connections.length === 0 && (
                <div className="text-sm text-gray-500">No connections yet.</div>
              )}
            </div>
          </div>
        </div>

        {/* Policies */}
        <div className="space-y-4">
          <div className="rounded-lg border bg-white p-4 shadow-sm">
            <h3 className="mb-3 font-medium">Add Policy</h3>
            <form className="space-y-3" onSubmit={createPolicy}>
              <div>
                <label className="block text-xs text-gray-600">Connection</label>
                <select
                  className="mt-1 w-full rounded border px-2 py-1"
                  value={newPolicy.connection_id}
                  onChange={(e) => setNewPolicy((p) => ({ ...p, connection_id: Number(e.target.value) }))}
                >
                  {connections.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.account_label} ({c.provider_name})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs text-gray-600">Policy Type</label>
                <input
                  className="mt-1 w-full rounded border px-2 py-1"
                  value={newPolicy.policy_type}
                  onChange={(e) => setNewPolicy((p) => ({ ...p, policy_type: e.target.value }))}
                />
              </div>
              <div>
                <label className="block text-xs text-gray-600">Policy JSON</label>
                <textarea
                  className="mt-1 w-full rounded border px-2 py-1 font-mono text-xs"
                  rows={6}
                  value={newPolicy.policy_json}
                  onChange={(e) => setNewPolicy((p) => ({ ...p, policy_json: e.target.value }))}
                />
                <p className="mt-1 text-xs text-gray-500">Must be valid JSON, e.g. {`{"daily_tokens":100000}`}</p>
              </div>
              <button
                type="submit"
                className="rounded bg-primary-600 px-3 py-1.5 text-sm text-white hover:bg-primary-700"
                disabled={loading || !newPolicy.connection_id}
              >
                Create
              </button>
            </form>
          </div>

          <div className="rounded-lg border bg-white p-4 shadow-sm">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-medium">Policies{selectedConn ? ` for ${selectedConn.account_label}` : ''}</h3>
              <button
                className="rounded border px-2 py-1 text-xs hover:bg-gray-50"
                onClick={() => loadAll(newPolicy.connection_id || undefined)}
              >
                Refresh
              </button>
            </div>
            <div className="space-y-2">
              {policies.map((p) => (
                <div key={p.id} className="rounded border px-3 py-2">
                  <div className="flex items-center justify-between">
                    <div className="text-sm font-medium">{p.policy_type}</div>
                    <div className="flex items-center gap-2">
                      <button
                        className="rounded border px-2 py-1 text-xs text-red-700 hover:bg-red-50"
                        onClick={() => { if (confirm('Delete policy?')) deletePolicy(p.id) }}
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                  <pre className="mt-1 overflow-auto rounded bg-gray-50 p-2 text-xs">{JSON.stringify(p.policy_json, null, 2)}</pre>
                </div>
              ))}
              {policies.length === 0 && (
                <div className="text-sm text-gray-500">No policies.</div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
