import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api'
import type { User, LoginRequest } from '@/types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))

  const isAuthenticated = ref(!!token.value)

  async function login(credentials: LoginRequest) {
    // 使用JSON格式登录，支持验证码
    const response = await api.post('/auth/login/json', credentials)
    
    token.value = response.data.access_token
    user.value = response.data.user
    isAuthenticated.value = true
    
    localStorage.setItem('token', token.value)
    api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
    
    return response.data
  }

  async function logout() {
    token.value = null
    user.value = null
    isAuthenticated.value = false
    localStorage.removeItem('token')
    delete api.defaults.headers.common['Authorization']
  }

  async function fetchCurrentUser() {
    try {
      const response = await api.get('/auth/me')
      user.value = response.data
      return response.data
    } catch (error) {
      await logout()
      throw error
    }
  }

  // 初始化时设置token
  if (token.value) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
  }

  return {
    user,
    token,
    isAuthenticated,
    login,
    logout,
    fetchCurrentUser
  }
})


