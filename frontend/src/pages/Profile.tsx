import React, { useEffect, useState } from 'react'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

type ProfileModel = {
  first_name: string
  last_name: string
  phone?: string
  summary?: string
  current_role?: string
  desired_role?: string
  linkedin_url?: string
  github_url?: string
  portfolio_url?: string
  auto_submit_enabled?: boolean
}

export default function Profile() {
  const [profile, setProfile] = useState<ProfileModel | null>(null)
  const [exists, setExists] = useState(false)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [twofa, setTwofa] = useState<{enabled:boolean, secret?:string, otpauth_url?:string} | null>(null)

  useEffect(() => {
    ;(async () => {
      try {
        const { data } = await api.get('/profiles/me')
        setProfile(data)
        setExists(true)
      } catch (e: any) {
        // 404 -> no profile yet
        setProfile({ first_name: '', last_name: '', phone: '', summary: '', current_role: '', desired_role: '', linkedin_url: '', github_url: '', portfolio_url: '', auto_submit_enabled: false })
        setExists(false)
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value, type, checked } = e.target as any
    setProfile((p) => ({ ...(p as ProfileModel), [name]: type === 'checkbox' ? checked : value }))
  }

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!profile) return
    setSaving(true)
    try {
      if (exists) {
        await api.put('/profiles/me', profile)
        toast.success('Profile updated')
      } else {
        await api.post('/profiles/me', profile)
        toast.success('Profile created')
        setExists(true)
      }
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Save failed')
    } finally {
      setSaving(false)
    }
  }

  const uploadResume = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    try {
      const form = new FormData()
      form.append('file', file)
      await api.post('/profiles/me/upload-resume', form, { headers: { 'Content-Type': 'multipart/form-data' } })
      toast.success('Resume uploaded')
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Upload failed')
    }
  }

  if (loading || !profile) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Profile</h1>
        <p className="text-gray-600">Manage your professional profile and preferences</p>
      </div>

  <form className="card space-y-4" onSubmit={saveProfile}>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">First Name</label>
            <input name="first_name" value={profile.first_name} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Last Name</label>
            <input name="last_name" value={profile.last_name} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Phone</label>
            <input name="phone" value={profile.phone || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Current Role</label>
            <input name="current_role" value={profile.current_role || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Desired Role</label>
            <input name="desired_role" value={profile.desired_role || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Summary</label>
            <textarea name="summary" value={profile.summary || ''} onChange={handleChange} rows={4} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">LinkedIn URL</label>
            <input name="linkedin_url" value={profile.linkedin_url || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">GitHub URL</label>
            <input name="github_url" value={profile.github_url || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Portfolio URL</label>
            <input name="portfolio_url" value={profile.portfolio_url || ''} onChange={handleChange} className="mt-1 w-full rounded border px-2 py-1" />
          </div>
        </div>
        <div className="flex items-center gap-3">
          <label className="inline-flex items-center gap-2 text-sm text-gray-700">
            <input type="checkbox" name="auto_submit_enabled" checked={!!profile.auto_submit_enabled} onChange={handleChange} />
            Enable Auto Submit
          </label>
        </div>
        <div className="flex items-center gap-3">
          <button type="submit" className="btn-primary" disabled={saving}>{saving ? 'Saving…' : (exists ? 'Update Profile' : 'Create Profile')}</button>
          <label className="btn-secondary cursor-pointer">
            <input type="file" className="hidden" onChange={uploadResume} accept=".pdf,.doc,.docx" />
            Upload Resume
          </label>
        </div>
      </form>

      {/* 2FA Settings */}
      <div className="card space-y-3">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Two-Factor Authentication</h2>
          <p className="text-gray-600 text-sm">Add an extra layer of security to your account.</p>
        </div>
        <div className="flex items-center gap-3">
          <button type="button" className="btn-secondary" onClick={async () => {
            try {
              const { data } = await api.post('/auth/2fa/setup')
              setTwofa({ enabled: true, ...data })
            } catch {}
          }}>Setup / Show QR</button>
          <button type="button" className="btn-primary" onClick={async () => {
            const code = prompt('Enter 6-digit code from your authenticator')
            if (!code) return
            try {
              await api.post(`/auth/2fa/enable?code=${encodeURIComponent(code)}`)
              alert('2FA enabled')
            } catch (e:any) {
              alert(e?.response?.data?.detail || 'Enable failed')
            }
          }}>Enable</button>
          <button type="button" className="btn-danger" onClick={async () => {
            const code = prompt('Enter 6-digit code to disable 2FA')
            if (!code) return
            try {
              await api.post(`/auth/2fa/disable?code=${encodeURIComponent(code)}`)
              alert('2FA disabled')
            } catch (e:any) {
              alert(e?.response?.data?.detail || 'Disable failed')
            }
          }}>Disable</button>
        </div>
        {twofa?.otpauth_url && (
          <div className="text-sm text-gray-700">
            <div className="mt-2">Scan in your authenticator app:</div>
            <div className="mt-1 break-all text-primary-700">{twofa.otpauth_url}</div>
          </div>
        )}
      </div>

      {/* Account tools */}
      <div className="card space-y-3">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Account Tools</h2>
          <p className="text-gray-600 text-sm">Export your data as JSON.</p>
        </div>
        <div>
          <button className="btn-secondary" onClick={async ()=>{
            const { data } = await api.get('/users/me/export')
            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
            const url = URL.createObjectURL(blob)
            const a = document.createElement('a')
            a.href = url
            a.download = 'export.json'
            document.body.appendChild(a)
            a.click()
            a.remove()
            URL.revokeObjectURL(url)
          }}>Download Export (JSON)</button>
        </div>
      </div>
    </div>
  )
}
