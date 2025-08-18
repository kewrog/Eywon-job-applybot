import React, { useState } from 'react'
import { useQuery } from 'react-query'
import { api } from '../lib/api'
import toast from 'react-hot-toast'
import { useNavigate } from 'react-router-dom'

interface JobClean {
  id: number
  job_raw_id: number
  title: string
  company: string
  location: string
  description: string
  application_url: string | null
  posted_date: string | null
  salary_range: string | null
  job_type: string | null
  remote_option: string | null
  visa_sponsorship: boolean
  source: string | null
  created_at: string
}

export default function Jobs() {
  const navigate = useNavigate()
  const [page, setPage] = useState(0)
  const limit = 25
  const { data: jobs, isLoading, refetch } = useQuery<JobClean[]>(
    ['jobs', page],
    async () => {
      const skip = page * limit
      const { data } = await api.get(`/jobs/?skip=${skip}&limit=${limit}`)
      return data
    },
  )

  const runDemoSearch = async () => {
    try {
      // Create a demo saved search
      const searchBody = {
        name: 'Demo Search',
        keywords: JSON.stringify(['python', 'backend']),
        location: 'Remote',
        job_type: 'full-time',
        sources: JSON.stringify(['linkedin', 'indeed']),
      }
      const { data: search } = await api.post('/searches/', searchBody)
      // Run pipeline
      await api.post(`/searches/${search.id}/run`)
      toast.success('Pipeline completed')
      await refetch()
    } catch (e: any) {
      toast.error(e.response?.data?.detail || 'Pipeline failed')
    }
  }

  const parseJD = async (jobId: number) => {
    try {
      await api.post('/jd/parse', null, { params: { job_id: jobId } })
      toast.success('JD parsed')
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'JD parse failed')
    }
  }

  const tailorForJob = async (jobId: number) => {
    try {
      const res = await api.post('/tailor/', null, { params: { job_id: jobId } })
      toast.success('Tailored artifacts created')
      navigate('/applications')
    } catch (e: any) {
      const msg = e?.response?.data?.detail || 'Tailor failed'
      if (msg.toLowerCase().includes('profile')) {
        toast.error('Profile required. Please complete your profile first.')
        navigate('/profile')
      } else {
        toast.error(msg)
      }
    }
  }

  const agentPrefill = async (jobId: number) => {
    navigate(`/agent`)
    // Optionally, we could pass state or query params and auto-run, but keep it simple for now.
  }

  const autoApply = async (jobId: number) => {
    try {
      const { data } = await api.post('/apply/auto', null, { params: { job_id: jobId } })
      if (data?.status === 'submitted') {
        toast.success('Auto-applied')
      } else if (data?.status === 'disabled') {
        toast.error('Auto-apply disabled by server')
      } else {
        toast('Auto-apply not supported for this site', { icon: 'ℹ️' })
      }
    } catch (e: any) {
      toast.error(e?.response?.data?.detail || 'Auto-apply failed')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Jobs</h1>
          <p className="text-gray-600">Browse and analyze job opportunities</p>
        </div>
        <button onClick={runDemoSearch} className="btn-primary">Run Demo Search</button>
      </div>

      <div className="card">
        {isLoading ? (
          <div className="text-center py-8 text-gray-500">Loading...</div>
        ) : jobs && jobs.length > 0 ? (
          <ul className="divide-y divide-gray-200">
            {jobs.map((job) => (
              <li key={job.id} className="py-4">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-lg font-medium text-gray-900">{job.title}</h3>
                    <p className="text-sm text-gray-600">{job.company} • {job.location}</p>
                    <p className="mt-2 text-gray-700 line-clamp-2">{job.description}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <button className="btn-secondary" onClick={() => parseJD(job.id)}>Parse JD</button>
                    <button className="btn-secondary" onClick={() => tailorForJob(job.id)}>Tailor</button>
                    {job.application_url && (
                      <a href={job.application_url} target="_blank" rel="noreferrer" className="btn-secondary">Open</a>
                    )}
                    <button className="btn-secondary" onClick={() => agentPrefill(job.id)}>Agent</button>
                    <button className="btn-secondary" onClick={() => autoApply(job.id)} title="Attempt auto-submit (GH/Lever)">Auto Apply</button>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <p>No jobs yet</p>
            <p className="text-sm">Click "Run Demo Search" to fetch sample jobs</p>
          </div>
        )}
        <div className="flex items-center justify-between mt-4">
          <button disabled={page === 0} className="btn-secondary disabled:opacity-50" onClick={() => setPage((p) => Math.max(0, p - 1))}>Previous</button>
          <span className="text-sm text-gray-600">Page {page + 1}</span>
          <button disabled={!jobs || jobs.length < limit} className="btn-secondary disabled:opacity-50" onClick={() => setPage((p) => p + 1)}>Next</button>
        </div>
      </div>
    </div>
  )
}
