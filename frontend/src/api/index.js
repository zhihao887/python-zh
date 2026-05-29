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

export const studentApi = {
  dashboard() {
    return apiRequest('/api/student/dashboard')
  },
  growth() {
    return apiRequest('/api/student/growth')
  },
  mistakes() {
    return apiRequest('/api/student/mistakes')
  },
  retryMistake(submissionId) {
    return apiRequest(`/api/student/mistakes/${encodeURIComponent(submissionId)}/retry`, {
      method: 'POST'
    })
  },
  recommendations() {
    return apiRequest('/api/student/recommendations')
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
  updateUserRole(userId, role) {
    return apiRequest(`/api/admin/users/${userId}/role`, {
      method: 'PATCH',
      body: { role }
    })
  },
  learningOverview() {
    return apiRequest('/api/admin/learning/overview')
  },
  studentLearning(userId) {
    return apiRequest(`/api/admin/learning/students/${encodeURIComponent(userId)}`)
  }
}

export const teacherApi = {
  dashboard() {
    return apiRequest('/api/teacher/dashboard')
  },
  exerciseGenerations() {
    return apiRequest('/api/teacher/exercise-generations')
  },
  exerciseGeneration(batchId) {
    return apiRequest(`/api/teacher/exercise-generations/${encodeURIComponent(batchId)}`)
  },
  generateExercises(payload) {
    return apiRequest('/api/teacher/exercise-generations', {
      method: 'POST',
      body: payload
    })
  },
  updateExerciseItem(itemId, payload) {
    return apiRequest(`/api/teacher/exercise-items/${encodeURIComponent(itemId)}`, {
      method: 'PATCH',
      body: payload
    })
  },
  publishExerciseItem(itemId, payload) {
    return apiRequest(`/api/teacher/exercise-items/${encodeURIComponent(itemId)}/publish`, {
      method: 'POST',
      body: payload
    })
  },
  learningModules() {
    return apiRequest('/api/teacher/learning-modules')
  }
}
