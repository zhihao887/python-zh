import { apiRequest } from './http'

export const authApi = {
  register(payload) {
    return apiRequest('/api/auth/register', { method: 'POST', body: payload })
  },
  login(payload) {
    return apiRequest('/api/auth/login', { method: 'POST', body: payload })
  },
  me() {
    return apiRequest('/api/auth/me')
  }
}

export const chatApi = {
  send(payload) {
    return apiRequest('/api/chat', { method: 'POST', body: payload })
  },
  sessions() {
    return apiRequest('/api/chat/sessions')
  },
  session(sessionId) {
    return apiRequest(`/api/chat/sessions/${encodeURIComponent(sessionId)}`)
  }
}

export const profileApi = {
  me() {
    return apiRequest('/api/profile/me')
  }
}

export const learningApi = {
  home() {
    return apiRequest('/api/learning/home')
  },
  modules() {
    return apiRequest('/api/learning/modules')
  },
  quest(questId) {
    return apiRequest(`/api/learning/quests/${encodeURIComponent(questId)}`)
  },
  submit(questId, payload) {
    return apiRequest(`/api/learning/quests/${encodeURIComponent(questId)}/submissions`, {
      method: 'POST',
      body: payload
    })
  },
  hint(questId, payload) {
    return apiRequest(`/api/learning/quests/${encodeURIComponent(questId)}/hint`, {
      method: 'POST',
      body: payload
    })
  }
}

export const adminApi = {
  users() {
    return apiRequest('/api/admin/users')
  },
  updateUserStatus(userId, status) {
    return apiRequest(`/api/admin/users/${userId}/status`, {
      method: 'PATCH',
      body: { status }
    })
  },
  learningOverview() {
    return apiRequest('/api/admin/learning/overview')
  },
  studentLearning(userId) {
    return apiRequest(`/api/admin/learning/students/${encodeURIComponent(userId)}`)
  }
}
