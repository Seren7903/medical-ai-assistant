import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 90000,
})

// 请求拦截器：自动附加 JWT Token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：统一错误处理
api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const status = err.response?.status
    const msg = err.response?.data?.detail || err.message || '请求失败'

    if (status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('username')
      ElMessage.error('登录已过期，请重新登录')
      // 非登录页才跳转
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    } else {
      ElMessage.error(msg)
    }
    return Promise.reject(new Error(msg))
  }
)

// 认证
export const register = (data) => api.post('/auth/register', data)
export const login = (data) => {
  const params = new URLSearchParams()
  params.append('username', data.username)
  params.append('password', data.password)
  return api.post('/auth/login', params)
}
export const getMe = () => api.get('/auth/me')

// 患者
export const listPatients = () => api.get('/patients')
export const getPatient = (id) => api.get(`/patients/${id}`)
export const decryptPatient = (id) => api.get(`/patients/${id}/decrypt`)
export const createPatient = (data) => api.post('/patients', data)
export const updatePatient = (id, data) => api.put(`/patients/${id}`, data)
export const deletePatient = (id) => api.delete(`/patients/${id}`)

// 病例
export const listCases = (params = {}) => api.get('/cases', { params })
export const getCase = (id) => api.get(`/cases/${id}`)
export const createCase = (data, patientId) => api.post('/cases', data, { params: { patient_id: patientId } })
export const updateCase = (id, data) => api.put(`/cases/${id}`, data)
export const deleteCase = (id) => api.delete(`/cases/${id}`)

// AI 诊断
export const diagnose = (data) => api.post('/diagnosis', data)

// 设置
export const getSettings = () => api.get('/settings')
export const updateSettings = (data) => api.put('/settings', data)
