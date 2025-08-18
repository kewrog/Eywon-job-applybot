import axios from 'axios'

// Use Vite dev proxy (see vite.config.ts) and point to API v1
export const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle errors
let isRefreshing = false
let pendingRequests: Array<(token: string | null) => void> = []

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        if (isRefreshing) {
          const token = await new Promise<string | null>((resolve) => pendingRequests.push(resolve))
          if (token) {
            originalRequest.headers.Authorization = `Bearer ${token}`
          }
          return api(originalRequest)
        }
        isRefreshing = true
        // Do a direct refresh call (mirrors AuthContext logic) using stored refresh token
        const refresh = localStorage.getItem('refresh_token')
        if (!refresh) throw new Error('No refresh token')
        const form = new URLSearchParams()
        form.append('username', refresh)
        form.append('password', 'x')
        const resp = await api.post('/auth/refresh', form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
        const { access_token, refresh_token } = resp.data
        if (access_token) {
          localStorage.setItem('token', access_token)
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
        }
        if (refresh_token) {
          localStorage.setItem('refresh_token', refresh_token)
        }
        pendingRequests.forEach((cb) => cb(access_token || null))
        pendingRequests = []
        originalRequest.headers.Authorization = `Bearer ${access_token}`
        return api(originalRequest)
      } catch (e) {
        pendingRequests.forEach((cb) => cb(null))
        pendingRequests = []
        localStorage.removeItem('token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
        return Promise.reject(e)
      } finally {
        isRefreshing = false
      }
    }
    return Promise.reject(error)
  }
)
