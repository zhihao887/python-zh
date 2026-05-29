<template>
  <main class="student-page student-dashboard-page">
    <header class="student-topbar">
      <RouterLink class="brand-link" to="/student/dashboard">
        <span class="brand-mark">Py</span>
        <span>学生学习中心</span>
      </RouterLink>
      <nav class="student-nav" aria-label="学生端导航">
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/student/mistakes">错题本</RouterLink>
        <RouterLink class="ghost-button" to="/student/growth">成长档案</RouterLink>
        <RouterLink class="ghost-button" to="/practice">练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/chat">AI 问答</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <LogOut aria-hidden="true" />
          退出
        </button>
      </nav>
    </header>

    <p v-if="error" class="form-error student-page-error">{{ error }}</p>
    <div v-if="loading" class="empty-state student-loading">正在整理你的学习路径...</div>

    <template v-else-if="dashboard">
      <section class="student-hero-panel">
        <div class="student-hero-copy">
          <p class="eyebrow">今日学习闭环</p>
          <h1>{{ dashboard.username }}，继续把 Python 节奏练稳。</h1>
          <p>
            已完成 {{ dashboard.completedQuests }}/{{ dashboard.totalQuests }} 个关卡，
            连续学习 {{ dashboard.streakDays }} 天。今天的重点是把推荐任务做完，再复盘一个薄弱点。
          </p>
          <div class="student-hero-actions">
            <RouterLink class="primary-button" :to="dashboard.todayTask?.targetPath || '/learn'">
              <Play aria-hidden="true" />
              {{ dashboard.todayTask?.actionText || '开始学习' }}
            </RouterLink>
            <RouterLink class="ghost-button" to="/student/growth">查看成长档案</RouterLink>
          </div>
        </div>
        <article class="student-level-card">
          <span>{{ dashboard.growth.title }}</span>
          <strong>Lv.{{ dashboard.growth.level }}</strong>
          <div class="student-xp-track" aria-label="等级进度">
            <i :style="{ width: `${dashboard.growth.progressPercent}%` }"></i>
          </div>
          <small>{{ dashboard.growth.currentXp }} XP / 下一级 {{ dashboard.growth.nextLevelXp }} XP</small>
        </article>
      </section>

      <section class="student-metric-grid">
        <article class="student-metric-card">
          <span>总进度</span>
          <strong>{{ dashboard.progressPercent }}%</strong>
          <small>{{ dashboard.completedQuests }} 个关卡已通过</small>
        </article>
        <article class="student-metric-card">
          <span>星星</span>
          <strong>{{ dashboard.totalStars }}</strong>
          <small>来自闯关表现</small>
        </article>
        <article class="student-metric-card">
          <span>徽章</span>
          <strong>{{ dashboard.earnedBadges }}</strong>
          <small>成长墙已点亮</small>
        </article>
        <article class="student-metric-card">
          <span>今日提交</span>
          <strong>{{ dashboard.todaySubmissions }}</strong>
          <small>通过 {{ dashboard.todayCompletedQuests }} 个关卡</small>
        </article>
      </section>

      <section class="student-dashboard-grid">
        <article class="student-panel student-task-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">今日任务</p>
              <h2>{{ dashboard.todayTask?.title }}</h2>
            </div>
            <span class="student-priority" :class="priorityClass(dashboard.todayTask?.priority)">
              {{ priorityLabel(dashboard.todayTask?.priority) }}
            </span>
          </div>
          <p>{{ dashboard.todayTask?.description }}</p>
          <RouterLink class="primary-button" :to="dashboard.todayTask?.targetPath || '/learn'">
            <ArrowRight aria-hidden="true" />
            {{ dashboard.todayTask?.estimatedMinutes || 10 }} 分钟完成
          </RouterLink>
        </article>

        <article class="student-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">AI 学习建议</p>
              <h2>下一步推荐</h2>
            </div>
          </div>
          <div class="student-recommend-list">
            <RouterLink
              v-for="item in dashboard.recommendations"
              :key="`${item.type}-${item.title}`"
              class="student-recommend-item"
              :to="item.targetPath"
            >
              <span>{{ item.estimatedMinutes }} 分钟</span>
              <strong>{{ item.title }}</strong>
              <small>{{ item.reason }}</small>
            </RouterLink>
          </div>
        </article>

        <article class="student-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">薄弱点</p>
              <h2>今天复盘这些</h2>
            </div>
            <RouterLink class="text-link" to="/student/mistakes">全部错题</RouterLink>
          </div>
          <div v-if="dashboard.weakConcepts.length" class="weak-concept-list">
            <RouterLink
              v-for="item in dashboard.weakConcepts"
              :key="item.concept"
              class="weak-concept-item"
              :to="item.targetPath"
            >
              <strong>{{ item.concept }}</strong>
              <span>{{ item.mistakeCount }} 次需要复盘</span>
              <small>{{ item.reason }}</small>
            </RouterLink>
          </div>
          <div v-else class="student-empty-inline">
            暂时没有明显薄弱点，保持现在的练习节奏就很好。
          </div>
        </article>

        <article class="student-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">最近活动</p>
              <h2>学习记录</h2>
            </div>
          </div>
          <div v-if="dashboard.recentActivities.length" class="student-activity-list">
            <RouterLink
              v-for="item in dashboard.recentActivities"
              :key="item.id"
              class="student-activity-item"
              :to="`/learn?questId=${item.questId}`"
            >
              <span :class="{ passed: item.passed }">{{ item.passed ? '通过' : '调整' }}</span>
              <strong>{{ item.questTitle }}</strong>
              <small>{{ item.message }} · {{ formatDate(item.createdAt) }}</small>
            </RouterLink>
          </div>
          <div v-else class="student-empty-inline">
            还没有提交记录。先完成一个关卡，这里会变成你的成长轨迹。
          </div>
        </article>
      </section>
    </template>
  </main>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowRight, LogOut, Play } from 'lucide-vue-next'
import { studentApi } from '../api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const dashboard = ref(null)
const loading = ref(false)
const error = ref('')

onMounted(loadDashboard)

async function loadDashboard() {
  loading.value = true
  error.value = ''
  try {
    dashboard.value = await studentApi.dashboard()
  } catch (err) {
    error.value = err.message || '学生首页加载失败'
  } finally {
    loading.value = false
  }
}

function priorityClass(priority) {
  return {
    high: priority === 'HIGH',
    medium: priority === 'MEDIUM',
    low: priority === 'LOW'
  }
}

function priorityLabel(priority) {
  return {
    HIGH: '重点',
    MEDIUM: '推荐',
    LOW: '探索'
  }[priority] || '推荐'
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
