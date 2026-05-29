import { defineStore } from 'pinia'
import { authApi } from '../api'

function readUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || 'null')
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token'),
    user: readUser(),
    bootstrapped: false
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token && state.user),
    isAdmin: (state) => state.user?.role === 'ADMIN',
    isTeacher: (state) => state.user?.role === 'TEACHER',
    canAccessTeacherDashboard: (state) => state.user?.role === 'TEACHER' || state.user?.role === 'ADMIN'
  },
  actions: {
    setSession({ token, user }) {
      this.token = token
      this.user = user
      localStorage.setItem('token', token)
      localStorage.setItem('user', JSON.stringify(user))
    },
    async login(payload) {
      const result = await authApi.login(payload)
      this.setSession(result)
      return result
    },
    async register(payload) {
      const result = await authApi.register(payload)
      this.setSession(result)
      return result
    },
    async bootstrap() {
      if (!this.token || this.bootstrapped) {
        this.bootstrapped = true
        return
      }
      try {
        this.user = await authApi.me()
        localStorage.setItem('user', JSON.stringify(this.user))
      } catch {
        this.logout()
      } finally {
        this.bootstrapped = true
      }
    },
    logout() {
      this.token = null
      this.user = null
      this.bootstrapped = true
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
})
