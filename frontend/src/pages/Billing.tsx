import { useEffect, useState } from 'react'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

type Plan = {
  id: number
  name: string
  code: string
  price_monthly: number
  currency: string
  features_json?: string
}

type Subscription = {
  id: number
  user_id: number
  plan_id: number
  status: string
  current_period_start?: string
  current_period_end?: string
  cancel_at_period_end: boolean
}

export default function Billing() {
  const [plans, setPlans] = useState<Plan[]>([])
  const [sub, setSub] = useState<Subscription | null>(null)
  const [loading, setLoading] = useState(false)

  const load = async () => {
    try {
      const [p, s] = await Promise.all([
        api.get('/billing/plans'),
        api.get('/billing/subscription'),
      ])
      setPlans(p.data || [])
      setSub(s.data || null)
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Failed to load billing')
    }
  }

  useEffect(() => {
    load()
    const params = new URLSearchParams(window.location.search)
    if (params.get('success')) {
      toast.success('Checkout successful')
    } else if (params.get('canceled')) {
      toast('Checkout canceled', { icon: 'ℹ️' })
    }
  }, [])

  const subscribe = async (code: string) => {
    setLoading(true)
    try {
      const res = await api.post('/billing/subscribe', { plan_code: code })
      if (res.data?.checkout_url) {
        // Stripe flow
        window.location.href = res.data.checkout_url
        return
      }
      toast.success('Subscription updated')
      await load()
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Subscribe failed')
    } finally {
      setLoading(false)
    }
  }

  const cancelAtPeriodEnd = async () => {
    setLoading(true)
    try {
      const res = await api.post('/billing/cancel')
      toast.success('Subscription will cancel at period end')
      await load()
      return res.data
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Cancel failed')
    } finally {
      setLoading(false)
    }
  }

  const resume = async () => {
    setLoading(true)
    try {
      const res = await api.post('/billing/resume')
      toast.success('Subscription resumed')
      await load()
      return res.data
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Resume failed')
    } finally {
      setLoading(false)
    }
  }

  const swap = async (code: string) => {
    setLoading(true)
    try {
      const res = await api.post('/billing/swap', { plan_code: code })
      if (res.data?.checkout_url) {
        window.location.href = res.data.checkout_url
        return
      }
      toast.success('Plan changed')
      await load()
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Swap failed')
    } finally {
      setLoading(false)
    }
  }

  const openPortal = async () => {
    setLoading(true)
    try {
      const { data } = await api.post('/billing/portal')
      if (data?.portal_url) {
        window.location.href = data.portal_url
      } else {
        toast.error('Portal not available')
      }
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Portal failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Billing</h1>
        <p className="text-gray-600">Pick a plan and manage your subscription.</p>
      </div>

      {sub && (
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-600">Current plan</p>
              <p className="text-lg font-medium">{plans.find(p => p.id === sub.plan_id)?.name || '—'}</p>
              {sub.current_period_end && (
                <p className="text-sm text-gray-500">Renews: {new Date(sub.current_period_end).toLocaleDateString()}</p>
              )}
            </div>
            <div className="flex items-center gap-2">
              {!sub.cancel_at_period_end ? (
                <button className="btn-secondary" disabled={loading} onClick={cancelAtPeriodEnd}>Cancel at period end</button>
              ) : (
                <button className="btn-secondary" disabled={loading} onClick={resume}>Resume</button>
              )}
              <button className="btn-secondary" disabled={loading} onClick={openPortal} title="Manage billing">
                Open Portal
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {plans.map((p) => (
          <div key={p.id} className="card">
            <h3 className="text-lg font-semibold">{p.name}</h3>
            <p className="mt-1 text-2xl font-bold">{p.price_monthly === 0 ? 'Free' : `${p.price_monthly} ${p.currency}/mo`}</p>
            {p.features_json && (() => {
              try {
                const feats = JSON.parse(p.features_json)
                return (
                  <ul className="mt-3 text-sm text-gray-700 list-disc ml-5 space-y-1">
          {Object.entries(feats).map(([k, v]) => (
                      <li key={k}>
            <span className="font-medium">{k.replace(/_/g, ' ')}</span>: {String(v)}
                      </li>
                    ))}
                  </ul>
                )
              } catch {
                return <pre className="mt-3 text-xs bg-gray-50 p-2 rounded overflow-x-auto">{p.features_json}</pre>
              }
            })()}
            <div className="flex gap-2 mt-4">
              <button
                disabled={loading}
                onClick={() => subscribe(p.code)}
                className="btn-primary flex-1 disabled:opacity-50"
              >
                Choose {p.name}
              </button>
              {sub && sub.plan_id !== p.id && (
                <button
                  disabled={loading}
                  onClick={() => swap(p.code)}
                  className="btn-secondary disabled:opacity-50"
                  title="Change to this plan"
                >
                  Swap
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
