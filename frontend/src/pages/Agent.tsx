import React, { useState } from 'react'
import { api } from '../lib/api'
import toast from 'react-hot-toast'

interface Artifact {
  id: number
  artifact_type: string
  file_path: string
  mime_type: string
  file_size?: number
  created_at: string
}

export default function Agent() {
  const [url, setUrl] = useState('')
  const [jobId, setJobId] = useState<string>('')
  const [applicationId, setApplicationId] = useState<number | null>(null)
  const [artifact, setArtifact] = useState<Artifact | null>(null)
  const [loading, setLoading] = useState(false)

  const runAgent = async () => {
    if (!url && !jobId) {
      toast.error('Enter a Job URL or Job ID')
      return
    }
    setLoading(true)
    setArtifact(null)
    try {
      const params: any = {}
      if (url) params.url = url
      if (jobId) params.job_id = Number(jobId)
      const { data } = await api.post('/apply/', null, { params })
      setApplicationId(data.application_id)
      toast.success('Agent prefilled and paused at submit')
      // fetch artifacts for this application
      const arts = await api.get(`/applications/${data.application_id}/artifacts`)
      const items: Artifact[] = arts.data || []
      if (items.length > 0) {
        // show the latest artifact (assumed last is latest from backend ordering)
        setArtifact(items[0])
      }
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Agent run failed')
    } finally {
      setLoading(false)
    }
  }

  const assistMode = async () => {
    if (!url && !jobId) {
      toast.error('Enter a Job URL or Job ID')
      return
    }
    setLoading(true)
    setArtifact(null)
    try {
      const params: any = { headless: false }
      if (url) params.url = url
      if (jobId) params.job_id = Number(jobId)
      const { data } = await api.post('/apply/', null, { params })
      setApplicationId(data.application_id)
      toast.success('Assist mode launched (browser visible)')
      const arts = await api.get(`/applications/${data.application_id}/artifacts`)
      const items: Artifact[] = arts.data || []
      if (items.length > 0) setArtifact(items[0])
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Assist mode failed')
    } finally {
      setLoading(false)
    }
  }

  const autoApply = async () => {
    if (!url && !jobId) {
      toast.error('Enter a Job URL or Job ID')
      return
    }
    setLoading(true)
    try {
      const params: any = {}
      if (url) params.url = url
      if (jobId) params.job_id = Number(jobId)
      const { data } = await api.post('/apply/auto', null, { params })
      if (data?.status === 'disabled') {
        toast.error('Auto-apply is disabled by server setting')
      } else if (data?.status === 'submitted') {
        setApplicationId(data.application_id)
        toast.success('Application submitted')
      } else {
        setApplicationId(data?.application_id || null)
        toast('Auto-apply not supported for this site', { icon: 'ℹ️' })
      }
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Auto-apply failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Agent</h1>
          <p className="text-gray-600">Prefill and pause on application forms. Provide a job URL or a known Job ID.</p>
        </div>
      </div>

      <div className="card space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Job URL</label>
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://careers.example.com/job/123"
              className="mt-1 w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
            <p className="mt-1 text-xs text-gray-500">If provided, URL takes precedence over Job ID.</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Job ID</label>
            <input
              type="number"
              value={jobId}
              onChange={(e) => setJobId(e.target.value)}
              placeholder="e.g. 42"
              className="mt-1 w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500"
            />
          </div>
        </div>
        <div className="flex items-center gap-3 flex-wrap">
          <button onClick={runAgent} disabled={loading} className="btn-primary disabled:opacity-50">
            {loading ? 'Running…' : 'Run Agent (prefill)'}
          </button>
          <button onClick={assistMode} disabled={loading} className="btn-secondary disabled:opacity-50" title="Headful browser">
            Assist Mode
          </button>
          <button onClick={autoApply} disabled={loading} className="btn-secondary disabled:opacity-50" title="Attempt auto-submit (GH/Lever)">
            Auto Apply
          </button>
          {applicationId && (
            <span className="text-sm text-gray-600">Application ID: {applicationId}</span>
          )}
        </div>
      </div>

      {artifact && (
        <div className="card">
          <h2 className="text-lg font-medium text-gray-900 mb-4">Latest Screenshot</h2>
          <div className="overflow-auto">
            <img
              src={`/api/v1/artifacts/${artifact.id}`}
              alt="Agent screenshot"
              className="rounded border border-gray-200 max-h-[70vh]"
            />
          </div>
        </div>
      )}
    </div>
  )
}
