import { createContext, useContext, useState, useCallback, type ReactNode } from 'react'
import * as authApi from '../api/auth'

interface AuthState {
  token: string | null
  username: string | null
  isLoggedIn: boolean
  loading: boolean
  error: string | null
  login: (u: string, p: string) => Promise<void>
  register: (u: string, p: string) => Promise<void>
  logout: () => void
  setError: (e: string | null) => void
}

const AuthContext = createContext<AuthState | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('tcm_token'))
  const [username, setUsername] = useState<string | null>(() => localStorage.getItem('tcm_username'))
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const login = useCallback(async (user: string, pass: string) => {
    setLoading(true); setError(null)
    try {
      const res = await authApi.login(user, pass)
      localStorage.setItem('tcm_token', res.access_token)
      localStorage.setItem('tcm_username', res.username)
      setToken(res.access_token)
      setUsername(res.username)
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Login failed')
      throw e
    } finally { setLoading(false) }
  }, [])

  const register = useCallback(async (user: string, pass: string) => {
    setLoading(true); setError(null)
    try {
      const res = await authApi.register(user, pass)
      localStorage.setItem('tcm_token', res.access_token)
      localStorage.setItem('tcm_username', res.username)
      setToken(res.access_token)
      setUsername(res.username)
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Register failed')
      throw e
    } finally { setLoading(false) }
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('tcm_token')
    localStorage.removeItem('tcm_username')
    setToken(null)
    setUsername(null)
  }, [])

  return (
    <AuthContext.Provider value={{ token, username, isLoggedIn: !!token, loading, error, login, register, logout, setError }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
