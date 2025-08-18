import React, { useEffect, useState } from 'react'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

type Application = {
  id: number
  job_clean_id: number
  status: string
  application_url?: string | null
  created_at: string
}

type Artifact = {
  id: number
  artifact_type: string
}
type EmailCandidate = { email: string; source: string; confidence: number }

export default function Applications() {
  const [apps, setApps] = useState<Application[]>([])
  const [loading, setLoading] = useState(true)
  const [emailOpen, setEmailOpen] = useState(false)
  const [emailAppId, setEmailAppId] = useState<number | null>(null)
  const [to, setTo] = useState('')
  const [subject, setSubject] = useState('Regarding my application')
  const [body, setBody] = useState('Hello,\n\nI wanted to express my interest in this role. Please find my tailored documents attached.\n\nBest regards,')
  const [attachId, setAttachId] = useState<number | ''>('')
  const [sending, setSending] = useState(false)
  const [emails, setEmails] = useState<Record<number, EmailCandidate[]>>({})

  useEffect(() => {
    ;(async () => {
      try {
        const { data } = await api.get('/applications/?limit=50')
        setApps(data)
      } finally {
        setLoading(false)
      }
    })()
  }, [])

  const openArtifacts = async (id: number) => {
    const { data } = await api.get(`/applications/${id}/artifacts`)
    const arts: Artifact[] = data
    if (arts.length === 0) return
    // open first artifact in a new tab
    window.open(`/api/v1/artifacts/${arts[0].id}`, '_blank')
  }

  const openEmail = (id: number) => {
    setEmailAppId(id)
    setEmailOpen(true)
  }

  const findEmails = async (appId: number) => {
    try {
      const app = apps.find(x => x.id === appId)
      if (!app) return
      const { data } = await api.get(`/jobs/${app.job_clean_id}/emails`)
      setEmails(prev => ({ ...prev, [appId]: data || [] }))
      if ((data || []).length > 0) {
        // prefill first candidate
        setTo(data[0].email)
      }
    } catch (e) {
      toast.error('No emails found')
    }
  }

  const sendEmail = async () => {
    if (!emailAppId) return
    if (!to) { toast.error('Recipient email required'); return }
    setSending(true)
    try {
      const params: any = { to, subject, body }
      if (attachId !== '') params.attach_artifact_id = Number(attachId)
      await api.post(`/applications/${emailAppId}/email`, null, { params })
      toast.success('Email sent')
      setEmailOpen(false)
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Email failed')
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Applications</h1>
        <p className="text-gray-600">Track your job applications and their status</p>
      </div>

      <div className="card">
        {loading ? (
          <div className="text-center py-8 text-gray-500">Loading…</div>
        ) : apps.length === 0 ? (
          <div className="text-center py-8 text-gray-500">No applications yet.</div>
        ) : (
          <ul className="divide-y divide-gray-200">
            {apps.map((a) => (
              <>
                <li key={`app-${a.id}`} className="py-3 flex items-center justify-between">
                  <div>
                    <div className="font-medium">Application #{a.id}</div>
                    <div className="text-xs text-gray-600">Status: {a.status}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    {a.application_url && (
                      <a className="btn-secondary" href={a.application_url} target="_blank" rel="noreferrer">Open Job</a>
                    )}
                    <button className="btn-secondary" onClick={() => openArtifacts(a.id)}>Artifacts</button>
                    <button className="btn-primary" onClick={() => openEmail(a.id)}>Email HR</button>
                    <button className="btn-secondary" onClick={() => findEmails(a.id)}>Find Emails</button>
                  </div>
                </li>
                {emails[a.id] && emails[a.id].length > 0 && (
                  <li key={`emails-${a.id}`} className="pb-3 -mt-2 text-sm text-gray-700">
                    <div className="flex flex-wrap gap-2">
                      {emails[a.id].map((c, idx) => (
                        <button
                          key={idx}
                          className="px-2 py-1 rounded border hover:bg-gray-50"
                          title={`${c.source} • ${c.confidence}`}
                          onClick={() => { setTo(c.email); setEmailAppId(a.id); setEmailOpen(true) }}
                        >
                          {c.email}
                        </button>
                      ))}
                    </div>
                  </li>
                )}
              </>
            ))}
          </ul>
        )}
      </div>

      {emailOpen && (
        <div className="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-lg w-full max-w-lg p-4 space-y-3">
            <div className="text-lg font-semibold">Send Email</div>
            <div>
              <label className="block text-sm text-gray-700">To</label>
              <input className="mt-1 w-full input" value={to} onChange={e=>setTo(e.target.value)} placeholder="hr@company.com" />
            </div>
            <div>
              <label className="block text-sm text-gray-700">Subject</label>
              <input className="mt-1 w-full input" value={subject} onChange={e=>setSubject(e.target.value)} />
            </div>
            <div>
              <label className="block text-sm text-gray-700">Body</label>
              <textarea className="mt-1 w-full input h-32" value={body} onChange={e=>setBody(e.target.value)} />
            </div>
            <div>
              <label className="block text-sm text-gray-700">Attach Artifact ID (optional)</label>
              <input className="mt-1 w-full input" type="number" value={attachId} onChange={e=>setAttachId(e.target.value as any)} placeholder="e.g. 101" />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button className="btn-secondary" onClick={()=>setEmailOpen(false)}>Cancel</button>
              <button className="btn-primary" disabled={sending} onClick={sendEmail}>{sending ? 'Sending…' : 'Send'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
