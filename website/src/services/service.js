import axios from 'axios'
import { ElMessage } from 'element-plus'
import { webStore } from '@/stores/store'

export const Service = axios.create({
  timeout: 7000,
  baseURL: import.meta.env.VITE_API_BASE_URL + '/v1/',
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
  xsrfCookieName: 'XSRF-TOKEN',
  xsrfHeaderName: 'X-XSRF-TOKEN',
})

Service.interceptors.request.use((request) => {
  const token = localStorage.getItem('token')
  if (token) {
    request.headers.Authorization = 'Basic ' + btoa(token + ':')
  }
  return request
})

let handlingAuthFailure = false
let lastErrorMessage = ''
let lastErrorAt = 0

function showGlobalError(message) {
  const now = Date.now()
  if (message === lastErrorMessage && now - lastErrorAt < 1500) return
  lastErrorMessage = message
  lastErrorAt = now
  ElMessage.error({ message, grouping: true })
}

function clearAuthState() {
  try {
    webStore().clearUser()
  } catch {
    // Pinia 尚未初始化时仍继续清理本地登录信息
  }
  localStorage.removeItem('token')
  localStorage.removeItem('user_name')
  localStorage.removeItem('login-param')
}

function handleUnauthorized() {
  if (handlingAuthFailure) return
  handlingAuthFailure = true
  clearAuthState()
  if (window.location.pathname !== '/login') {
    ElMessage.warning({ message: '登录已过期，请重新登录', grouping: true })
    window.setTimeout(() => {
      window.location.replace('/login')
    }, 600)
  }
}

Service.interceptors.response.use(
  (response) => {
    handlingAuthFailure = false
    return response.data
  },
  (error) => {
    const status = error.response?.status
    const responseData = error.response?.data

    if (status === 401) {
      handleUnauthorized()
      error.userMessage = '登录已过期，请重新登录'
      error.isGloballyNotified = true
      return Promise.reject(error)
    }

    let message = '请求失败，请稍后重试'
    if (error.code === 'ECONNABORTED' || /timeout/i.test(error.message || '')) {
      message = '请求超时，请稍后重试'
    } else if (!error.response) {
      message = '网络连接失败，请检查网络后重试'
    } else if (status === 403) {
      message = '无权限执行此操作'
    } else if (status === 404) {
      message = '请求的资源不存在'
    } else if (status >= 500) {
      message = '服务器暂时无法处理请求，请稍后重试'
    } else if (responseData && typeof responseData === 'object' && typeof responseData.msg === 'string' && responseData.msg) {
      message = responseData.msg
    }

    error.userMessage = message
    showGlobalError(message)
    error.isGloballyNotified = true
    return Promise.reject(error)
  },
)
