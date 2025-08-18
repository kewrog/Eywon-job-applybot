import { useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

export default function OAuthCallback() {
  const { completeOAuth } = useAuth()
  const loc = useLocation()
  const nav = useNavigate()

  useEffect(() => {
    const run = async () => {
      const params = new URLSearchParams(loc.search)
      const code = params.get('code')
      const state = params.get('state')
      const err = params.get('error')
      if (err) {
        toast.error(`OAuth error: ${err}`)
        nav('/login', { replace: true })
        return
      }
      if (!code) {
        toast.error('Missing OAuth code')
        nav('/login', { replace: true })
        return
      }
      try {
        const qs = new URLSearchParams()
        qs.set('code', code)
        if (state) qs.set('state', state)
        const { data } = await api.get(`/auth/oauth/google/callback?${qs.toString()}`)
        if (data?.access_token) {
          await completeOAuth(data.access_token, data.refresh_token)
          toast.success('Signed in with Google')
          nav('/app', { replace: true })
        } else {
          throw new Error('No token returned')
        }
      } catch (e: any) {
        toast.error(e?.response?.data?.detail || 'OAuth failed')
        nav('/login', { replace: true })
      }
    }
    run()
  }, [loc.search])

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-gray-700">Finishing sign-in…</div>
    </div>
  )
}
