import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '@/api'

interface User {
  id: string
  username: string
  email?: string
  real_name?: string
  role: string
  status: string
}

interface AuthState {
  user: User | null
  accessToken: string | null
  refreshTokenValue: string | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
  refreshToken: () => Promise<void>
  setUser: (user: User) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshTokenValue: null,
      isAuthenticated: false,

      login: async (username: string, password: string) => {
        const response = await api.post('/api/v1/auth/login', {
          username,
          password,
        })
        
        const { access_token, refresh_token, user } = response.data
        
        set({
          user,
          accessToken: access_token,
          refreshTokenValue: refresh_token,
          isAuthenticated: true,
        })
      },

      logout: () => {
        set({
          user: null,
          accessToken: null,
          refreshTokenValue: null,
          isAuthenticated: false,
        })
      },

      refreshToken: async () => {
        const { refreshTokenValue } = get()
        
        if (!refreshToken) {
          throw new Error('No refresh token')
        }
        
        const response = await api.post('/api/v1/auth/refresh', {
          refresh_token: refreshTokenValue,
        })
        
        const { access_token, refresh_token } = response.data
        
        set({
          accessToken: access_token,
          refreshTokenValue: refresh_token,
        })
      },

      setUser: (user: User) => {
        set({ user })
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        refreshTokenValue: state.refreshTokenValue,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)

// 添加请求拦截器来自动添加token
api.interceptors.request.use((config) => {
  const { accessToken } = useAuthStore.getState()
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }
  return config
})

// 添加响应拦截器来处理token过期
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        await get().refreshToken()
        return api(originalRequest)
      } catch {
        get().logout()
        window.location.href = '/login'
      }
    }
    
    return Promise.reject(error)
  }
)