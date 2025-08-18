import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { api } from '../lib/api'

interface User {
  id: number
  email: string
  is_active: boolean
  is_verified: boolean
}

interface AuthContextType {
  user: User | null
  token: string | null
  login: (email: string, password: string) => Promise<void>
  refreshToken: () => Promise<boolean>
  register: (email: string, password: string) => Promise<void>
  logout: () => void
  isLoading: boolean
  completeOAuth: (accessToken: string, refreshToken?: string | null) => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))
  const [refresh, setRefresh] = useState<string | null>(localStorage.getItem('refresh_token'))
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (token) {
      // Set token in API headers
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
      
      // Fetch user data
      fetchUser()
    } else {
      setIsLoading(false)
    }
  }, [token])

  const fetchUser = async () => {
    try {
  const response = await api.get('/users/me')
      setUser(response.data)
    } catch (error) {
      console.error('Failed to fetch user:', error)
      logout()
    } finally {
      setIsLoading(false)
    }
  }

  const login = async (email: string, password: string) => {
    const form = new URLSearchParams()
    form.append('username', email)
    form.append('password', password)
  const response = await api.post('/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
    
    const { access_token, refresh_token } = response.data
    setToken(access_token)
    localStorage.setItem('token', access_token)
    if (refresh_token) {
      setRefresh(refresh_token)
      localStorage.setItem('refresh_token', refresh_token)
    }
    
    // Fetch user data
    await fetchUser()
  }

  const completeOAuth = async (accessToken: string, refreshToken?: string | null) => {
    setToken(accessToken)
    localStorage.setItem('token', accessToken)
    api.defaults.headers.common['Authorization'] = `Bearer ${accessToken}`
    if (refreshToken) {
      setRefresh(refreshToken)
      localStorage.setItem('refresh_token', refreshToken)
    }
    await fetchUser()
  }

  const register = async (email: string, password: string) => {
  await api.post('/auth/register', {
      email,
      password,
    })
  }

  const refreshToken = async (): Promise<boolean> => {
    try {
      if (!refresh) return false
      const form = new URLSearchParams()
      // send refresh token in username field per backend MVP
      form.append('username', refresh)
      form.append('password', 'x')
      const resp = await api.post('/auth/refresh', form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
      const { access_token, refresh_token } = resp.data
      if (access_token) {
        setToken(access_token)
        localStorage.setItem('token', access_token)
        api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
      }
      if (refresh_token) {
        setRefresh(refresh_token)
        localStorage.setItem('refresh_token', refresh_token)
      }
      return true
    } catch {
      logout()
      return false
    }
  }

  const logout = () => {
    setUser(null)
    setToken(null)
  setRefresh(null)
    localStorage.removeItem('token')
  localStorage.removeItem('refresh_token')
    delete api.defaults.headers.common['Authorization']
  }

  const value = {
    user,
    token,
    login,
  refreshToken,
    register,
    logout,
    isLoading,
  completeOAuth,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}
