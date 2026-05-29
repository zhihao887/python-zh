<template>
  <main class="admin-page">
    <header class="admin-topbar">
      <div>
        <p class="eyebrow">管理员</p>
        <h1>用户列表</h1>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/admin/learning">学习看板</RouterLink>
        <RouterLink class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/learn">学生端</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M16 17l5-5-5-5M21 12H9M13 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8" />
          </svg>
          退出
        </button>
      </div>
    </header>

    <section class="admin-table-wrap">
      <div class="table-toolbar">
        <strong>{{ users.length }} 个账号</strong>
        <button class="ghost-button" type="button" :disabled="loading" @click="loadUsers">刷新</button>
      </div>

      <p v-if="error" class="form-error">{{ error }}</p>

      <table class="admin-table">
        <thead>
          <tr>
            <th>用户</th>
            <th>邮箱</th>
            <th>角色</th>
            <th>状态</th>
            <th>注册时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.username }}</td>
            <td>{{ user.email }}</td>
            <td>
              <select
                class="role-select"
                :value="user.role"
                :disabled="loading || user.id === auth.user?.id || user.role === 'ADMIN'"
                @change="updateRole(user, $event.target.value)"
              >
                <option value="STUDENT">学生</option>
                <option value="TEACHER">教师</option>
                <option v-if="user.role === 'ADMIN'" value="ADMIN">管理员</option>
              </select>
            </td>
            <td>
              <span class="status-pill" :class="user.status === 'ACTIVE' ? 'ok' : 'off'">
                {{ user.status === 'ACTIVE' ? '启用' : '禁用' }}
              </span>
            </td>
            <td>{{ formatDate(user.createdAt) }}</td>
            <td>
              <button
                class="small-button"
                type="button"
                :disabled="loading || user.id === auth.user?.id"
                @click="toggleStatus(user)"
              >
                {{ user.status === 'ACTIVE' ? '禁用' : '启用' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="!loading && users.length === 0" class="empty-state">暂无用户</div>
      <div v-if="loading" class="empty-state">加载中...</div>
    </section>
  </main>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { adminApi } from '../api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const users = ref([])
const loading = ref(false)
const error = ref('')

onMounted(loadUsers)

async function loadUsers() {
  loading.value = true
  error.value = ''
  try {
    users.value = await adminApi.users()
  } catch (err) {
    error.value = err.message || '用户列表加载失败'
  } finally {
    loading.value = false
  }
}

async function toggleStatus(user) {
  loading.value = true
  error.value = ''
  try {
    const nextStatus = user.status === 'ACTIVE' ? 'DISABLED' : 'ACTIVE'
    const updated = await adminApi.updateUserStatus(user.id, nextStatus)
    users.value = users.value.map((item) => (item.id === updated.id ? updated : item))
  } catch (err) {
    error.value = err.message || '状态更新失败'
  } finally {
    loading.value = false
  }
}

async function updateRole(user, role) {
  if (role === user.role) {
    return
  }
  loading.value = true
  error.value = ''
  try {
    const updated = await adminApi.updateUserRole(user.id, role)
    users.value = users.value.map((item) => (item.id === updated.id ? updated : item))
  } catch (err) {
    error.value = err.message || '角色更新失败'
  } finally {
    loading.value = false
  }
}

function roleLabel(role) {
  const labels = {
    ADMIN: '管理员',
    TEACHER: '教师',
    STUDENT: '学生'
  }
  return labels[role] || role
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
