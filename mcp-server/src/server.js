#!/usr/bin/env node
import 'dotenv/config'
import axios from 'axios'
import { Server, stdioTransport } from '@modelcontextprotocol/sdk'

const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:8000'
const API_PREFIX = process.env.API_PREFIX || '/api/v1'
const AUTH_TOKEN = process.env.AUTH_TOKEN || ''

const api = axios.create({
	baseURL: BACKEND_URL + API_PREFIX,
	headers: {
		'Content-Type': 'application/json',
	},
})

api.interceptors.request.use((config) => {
	if (AUTH_TOKEN) {
		config.headers.Authorization = `Bearer ${AUTH_TOKEN}`
	}
	return config
})

const server = new Server({
	name: 'job-agent-mcp',
	version: '0.1.0',
})

server.tool('list_saved_searches', async () => {
	const { data } = await api.get('/searches/')
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('create_saved_search', async (args) => {
	const { data } = await api.post('/searches/', args)
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('run_saved_search', async (args) => {
	const { search_id } = args
	const { data } = await api.post(`/searches/${search_id}/run`)
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('fetch_jobs', async (args) => {
	const params = {}
	if (args.search_id) params.search_id = args.search_id
	const { data } = await api.post('/jobs/fetch', null, { params })
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('list_jobs', async (args) => {
	const params = { limit: args?.limit || 50 }
	if (args?.search_id) params.search_id = args.search_id
	const { data } = await api.get('/jobs/', { params })
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('parse_jd', async (args) => {
	const { job_id, jd_text } = args
	const { data } = await api.post('/jd/parse', { job_id, jd_text })
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('calculate_fit', async (args) => {
	const { job_id } = args
	const { data } = await api.post(`/jobs/${job_id}/calculate-fit`)
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('tailor', async (args) => {
	const { job_id } = args
	const { data } = await api.post('/tailor', { job_id })
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('apply', async (args) => {
	const { job_id, url } = args
	const { data } = await api.post('/apply', { job_id, url })
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

server.tool('job_stats', async () => {
	const { data } = await api.get('/jobs/stats/summary')
	return { content: [{ type: 'text', text: JSON.stringify(data) }] }
})

const transport = stdioTransport()
await server.connect(transport)
