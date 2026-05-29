<template>
  <main class="admin-page learning-admin-page">
    <header class="admin-topbar">
      <div>
        <p class="eyebrow">学习数据看板</p>
        <h1>Python 闯关运营概览</h1>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/admin/users">用户管理</RouterLink>
        <RouterLink class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/learn">学生端</RouterLink>
        <button class="ghost-button" type="button" @click="logout">退出</button>
      </div>
    </header>

    <p v-if="error" class="form-error">{{ error }}</p>

    <section class="admin-metrics">
      <article class="metric-card">
        <span>学生数</span>
        <strong>{{ overview?.studentCount ?? 0 }}</strong>
      </article>
      <article class="metric-card">
        <span>今日活跃</span>
        <strong>{{ overview?.activeToday ?? 0 }}</strong>
      </article>
      <article class="metric-card">
        <span>平均完成</span>
        <strong>{{ overview?.averageCompletedQuests ?? 0 }}</strong>
      </article>
      <article class="metric-card">
        <span>总关卡</span>
        <strong>{{ overview?.totalQuests ?? 0 }}</strong>
      </article>
    </section>

    <section class="admin-dashboard-grid">
      <article class="admin-table-wrap">
        <div class="table-toolbar">
          <strong>学生进度</strong>
          <button class="ghost-button" type="button" :disabled="loading" @click="loadOverview">刷新</button>
        </div>
        <table class="admin-table">
          <thead>
            <tr>
              <th>学生</th>
              <th>完成</th>
              <th>星星</th>
              <th>徽章</th>
              <th>最近活动</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in overview?.students || []" :key="student.userId">
              <td>{{ student.username }}</td>
              <td>{{ student.completedQuests }}/{{ student.totalQuests }}</td>
              <td>{{ student.totalStars }}</td>
              <td>{{ student.earnedBadges }}</td>
              <td>{{ formatDate(student.lastActivityAt) }}</td>
            </tr>
          </tbody>
        </table>
        <div v-if="!loading && !(overview?.students || []).length" class="empty-state">暂无学生进度</div>
      </article>

      <aside class="admin-side-stack">
        <article class="admin-table-wrap">
          <div class="table-toolbar">
            <strong>薄弱知识点</strong>
          </div>
          <div class="weak-topic-list">
            <span v-for="topic in overview?.weakConcepts || []" :key="topic" class="tag tag-warning">{{ topic }}</span>
            <p v-if="!(overview?.weakConcepts || []).length" class="muted">暂无明显薄弱点</p>
          </div>
        </article>

        <article class="admin-table-wrap">
          <div class="table-toolbar">
            <strong>最近提交</strong>
          </div>
          <div class="submission-feed">
            <div v-for="item in overview?.recentSubmissions || []" :key="item.id" class="submission-item">
              <span :class="item.passed ? 'ok' : 'off'">{{ item.passed ? '通过' : '未过' }}</span>
              <strong>{{ item.username }} · {{ item.questTitle }}</strong>
              <small>{{ formatDate(item.createdAt) }}</small>
            </div>
            <p v-if="!(overview?.recentSubmissions || []).length" class="muted">暂无提交记录</p>
          </div>
        </article>
      </aside>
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
const overview = ref(null)
const loading = ref(false)
const error = ref('')

onMounted(loadOverview)

async function loadOverview() {
  loading.value = true
  error.value = ''
  try {
    overview.value = await adminApi.learningOverview()
  } catch (err) {
    error.value = err.message || '学习看板加载失败'
  } finally {
    loading.value = false
  }
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
