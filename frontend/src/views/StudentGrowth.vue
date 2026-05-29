<template>
  <main class="student-page student-growth-page">
    <header class="student-topbar">
      <RouterLink class="brand-link" to="/student/dashboard">
        <span class="brand-mark">Py</span>
        <span>成长档案</span>
      </RouterLink>
      <nav class="student-nav" aria-label="学生端导航">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/student/mistakes">错题本</RouterLink>
        <RouterLink class="ghost-button" to="/chat">AI 问答</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <LogOut aria-hidden="true" />
          退出
        </button>
      </nav>
    </header>

    <p v-if="error" class="form-error student-page-error">{{ error }}</p>
    <div v-if="loading" class="empty-state student-loading">正在生成成长档案...</div>

    <template v-else-if="growth">
      <section class="growth-hero">
        <div>
          <p class="eyebrow">成长等级</p>
          <h1>{{ profile.username || 'Python Explorer' }} · {{ growthLevel.title }}</h1>
          <p>
            Lv.{{ growthLevel.level }}，{{ growthLevel.currentXp }} XP。
            已通过 {{ profile.completedQuests || 0 }}/{{ profile.totalQuests || 0 }} 个关卡，
            连续学习 {{ profile.streakDays || 0 }} 天。
          </p>
        </div>
        <div class="growth-ring" :style="{ '--growth': `${growthLevel.progressPercent}%` }">
          <strong>{{ growthLevel.progressPercent }}%</strong>
          <span>下一级</span>
        </div>
      </section>

      <section class="student-metric-grid growth-summary-grid">
        <article class="student-metric-card">
          <span>总星星</span>
          <strong>{{ profile.totalStars || 0 }}</strong>
          <small>来自闯关表现</small>
        </article>
        <article class="student-metric-card">
          <span>关卡 XP</span>
          <strong>{{ xpBreakdown.questXp }}</strong>
          <small>完成任务获得</small>
        </article>
        <article class="student-metric-card">
          <span>连续学习</span>
          <strong>{{ xpBreakdown.streakXp }}</strong>
          <small>坚持奖励 XP</small>
        </article>
        <article class="student-metric-card">
          <span>本周目标</span>
          <strong>{{ weeklyGoal.progressPercent }}%</strong>
          <small>{{ weeklyGoal.message }}</small>
        </article>
      </section>

      <section class="growth-grid">
        <article class="student-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">模块进度</p>
              <h2>学习地图</h2>
            </div>
          </div>
          <div class="module-progress-list">
            <article v-for="module in modules" :key="module.code" class="module-progress-item">
              <div>
                <strong>{{ module.title }}</strong>
                <span>{{ module.completedQuests }}/{{ module.totalQuests }} 已完成</span>
              </div>
              <div class="student-xp-track">
                <i :style="{ width: `${modulePercent(module)}%`, backgroundColor: module.accentColor }"></i>
              </div>
            </article>
          </div>
        </article>

        <article class="student-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">学习日历</p>
              <h2>最近 14 天</h2>
            </div>
          </div>
          <div class="learning-calendar">
            <span
              v-for="day in learningDays"
              :key="day.date"
              :class="calendarClass(day)"
              :title="dayTitle(day)"
            >
              {{ shortDate(day.date) }}
            </span>
          </div>
        </article>

        <article class="student-panel growth-milestone-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">下一步</p>
              <h2>成长里程碑</h2>
            </div>
          </div>
          <div v-if="nextMilestones.length" class="student-recommend-list">
            <RouterLink
              v-for="item in nextMilestones"
              :key="`${item.type}-${item.title}`"
              class="student-recommend-item"
              :to="item.targetPath"
            >
              <span>{{ item.rewardXp }} XP</span>
              <strong>{{ item.title }}</strong>
              <small>{{ item.description }}</small>
            </RouterLink>
          </div>
          <div v-else class="student-empty-inline">
            暂时没有新的里程碑，继续完成关卡后这里会自动刷新。
          </div>
        </article>

        <article class="student-panel growth-badge-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">徽章墙</p>
              <h2>{{ achievements.length }} 枚徽章</h2>
            </div>
          </div>
          <div v-if="achievements.length" class="growth-badge-grid">
            <article
              v-for="badge in achievements"
              :key="badge.code"
              class="growth-badge-card"
              :style="{ '--badge-color': badge.color }"
            >
              <Award aria-hidden="true" />
              <strong>{{ badge.title }}</strong>
              <span>{{ badge.description }}</span>
            </article>
          </div>
          <div v-else class="student-empty-inline">
            完成第一个关卡后，第一枚徽章会出现在这里。
          </div>
        </article>
      </section>
    </template>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { Award, LogOut } from 'lucide-vue-next'
import { studentApi } from '../api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const growth = ref(null)
const loading = ref(false)
const error = ref('')
const emptyGrowthLevel = {
  level: 1,
  title: 'Python 新手',
  currentXp: 0,
  currentLevelXp: 0,
  nextLevelXp: 320,
  progressPercent: 0
}
const emptyXpBreakdown = {
  questXp: 0,
  starXp: 0,
  badgeXp: 0,
  streakXp: 0,
  totalXp: 0
}
const emptyWeeklyGoal = {
  targetCompletedQuests: 3,
  completedThisWeek: 0,
  progressPercent: 0,
  status: 'START',
  message: '本周完成 3 个关卡，就能达成阶段目标。'
}

const profile = computed(() => growth.value || {})
const growthLevel = computed(() => ({
  ...emptyGrowthLevel,
  ...(growth.value?.growth || {})
}))
const xpBreakdown = computed(() => ({
  ...emptyXpBreakdown,
  ...(growth.value?.xpBreakdown || {})
}))
const weeklyGoal = computed(() => ({
  ...emptyWeeklyGoal,
  ...(growth.value?.weeklyGoal || {})
}))
const modules = computed(() => growth.value?.modules || [])
const learningDays = computed(() => growth.value?.learningDays || [])
const achievements = computed(() => growth.value?.achievements || [])
const nextMilestones = computed(() => growth.value?.nextMilestones || [])

onMounted(loadGrowth)

async function loadGrowth() {
  loading.value = true
  error.value = ''
  try {
    growth.value = await studentApi.growth()
  } catch (err) {
    error.value = err.message || '成长档案加载失败'
  } finally {
    loading.value = false
  }
}

function modulePercent(module) {
  if (!module.totalQuests) {
    return 0
  }
  return Math.round((module.completedQuests / module.totalQuests) * 100)
}

function calendarClass(day) {
  return {
    active: Number(day.submissions || 0) > 0,
    completed: Number(day.completedQuests || 0) > 0
  }
}

function shortDate(value) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return '-'
  }
  return `${date.getMonth() + 1}/${date.getDate()}`
}

function dayTitle(day) {
  return `${day.date || '-'}: ${day.summary || `${day.submissions || 0} 次提交`}`
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
