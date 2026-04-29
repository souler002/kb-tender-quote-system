import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export default api

// API 模块
export const authApi = {
  login: (username: string, password: string) =>
    api.post('/api/v1/auth/login', { username, password }),
  logout: () => api.post('/api/v1/auth/logout'),
  getCurrentUser: () => api.get('/api/v1/auth/me'),
  refreshToken: (refreshToken: string) =>
    api.post('/api/v1/auth/refresh', { refresh_token: refreshToken }),
}

export const usersApi = {
  list: (params?: any) => api.get('/api/v1/users', { params }),
  get: (id: string) => api.get(`/api/v1/users/${id}`),
  create: (data: any) => api.post('/api/v1/users', data),
  update: (id: string, data: any) => api.put(`/api/v1/users/${id}`, data),
  delete: (id: string) => api.delete(`/api/v1/users/${id}`),
}

export const productsApi = {
  list: (params?: any) => api.get('/api/v1/products', { params }),
  get: (id: string) => api.get(`/api/v1/products/${id}`),
  create: (data: any) => api.post('/api/v1/products', data),
  update: (id: string, data: any) => api.put(`/api/v1/products/${id}`, data),
  delete: (id: string) => api.delete(`/api/v1/products/${id}`),
  listPrices: (id: string) => api.get(`/api/v1/products/${id}/prices`),
  createPrice: (id: string, data: any) => 
    api.post(`/api/v1/products/${id}/prices`, data),
}

export const tendersApi = {
  listTasks: (params?: any) => api.get('/api/v1/tenders/tasks', { params }),
  getTask: (id: string) => api.get(`/api/v1/tenders/tasks/${id}`),
  createTask: (data: any) => api.post('/api/v1/tenders/tasks', data),
  updateTask: (id: string, data: any) => api.put(`/api/v1/tenders/tasks/${id}`, data),
  analyzeTender: (id: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/api/v1/tenders/tasks/${id}/analyze`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  listHistory: (params?: any) => api.get('/api/v1/tenders/history', { params }),
}

export const quotationsApi = {
  list: (params?: any) => api.get('/api/v1/quotations', { params }),
  get: (id: string) => api.get(`/api/v1/quotations/${id}`),
  create: (data: any) => api.post('/api/v1/quotations', data),
  update: (id: string, data: any) => api.put(`/api/v1/quotations/${id}`, data),
  delete: (id: string) => api.delete(`/api/v1/quotations/${id}`),
  chat: (message: string, projectName?: string) =>
    api.post('/api/v1/quotations/chat', { message, project_name: projectName }),
}