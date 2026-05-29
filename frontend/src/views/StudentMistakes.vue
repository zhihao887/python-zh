<template>
  <main class="student-page student-mistakes-page">
    <header class="student-topbar">
      <RouterLink class="brand-link" to="/student/dashboard">
        <span class="brand-mark">Py</span>
        <span>错题复盘中心</span>
      </RouterLink>
      <nav class="student-nav" aria-label="学生端导航">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/student/growth">成长档案</RouterLink>
        <RouterLink class="ghost-button" to="/chat">AI 问答</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <LogOut aria-hidden="true" />
          退出
        </button>
      </nav>
    </header>

    <p v-if="error" class="form-error student-page-error">{{ error }}</p>
    <div v-if="loading" class="empty-state student-loading">正在整理错题记录...</div>

    <template v-else-if="mistakeBook">
      <section class="mistake-hero">
        <div>
          <p class="eyebrow">错题本</p>
          <h1>把错误变成下一次通过的线索。</h1>
          <p>系统会按知识点和错误类型聚合你的提交记录，优先复盘最近和最高频的问题。</p>
        </div>
        <RouterLink class="primary-button" to="/learn">
          <RotateCcw aria-hidden="true" />
          回到闯关
        </RouterLink>
      </section>

      <section class="student-metric-grid mistake-summary-grid">
        <article class="student-metric-card">
          <span>待复盘</span>
          <strong>{{ mistakeSummary.pendingCount }}</strong>
          <small>优先处理的新错题</small>
        </article>
        <article class="student-metric-card">
          <span>已重练</span>
          <strong>{{ mistakeSummary.retriedCount }}</strong>
          <small>已经回到关卡尝试</small>
        </article>
        <article class="student-metric-card">
          <span>已掌握</span>
          <strong>{{ mistakeSummary.masteredCount }}</strong>
          <small>掌握率 {{ mistakeSummary.masteryRate }}%</small>
        </article>
        <article class="student-metric-card">
          <span>高频知识点</span>
          <strong class="metric-word">{{ mistakeSummary.topConcept || '暂无' }}</strong>
          <small>今日建议 {{ mistakeSummary.todaySuggestedCount }} 条</small>
        </article>
      </section>

      <section class="mistake-layout">
        <aside class="student-panel mistake-filter-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">薄弱知识点</p>
              <h2>筛选复盘</h2>
            </div>
          </div>
          <button
            class="mistake-filter"
            :class="{ active: !activeConcept }"
            type="button"
            @click="activeConcept = ''"
          >
            全部错题
          </button>
          <button
            v-for="item in weakConcepts"
            :key="item.concept"
            class="mistake-filter"
            :class="{ active: activeConcept === item.concept }"
            type="button"
            @click="activeConcept = item.concept"
          >
            <strong>{{ item.concept }}</strong>
            <span>{{ item.mistakeCount }} 次</span>
          </button>
        </aside>

        <section class="student-panel mistake-list-panel">
          <div class="student-panel-head">
            <div>
              <p class="eyebrow">复盘清单</p>
              <h2>{{ activeConcept || '全部错题' }}</h2>
            </div>
            <span class="student-count-pill">{{ filteredMistakes.length }} 条</span>
          </div>

          <div v-if="filteredMistakes.length" class="mistake-list">
            <article v-for="item in filteredMistakes" :key="item.submissionId" class="mistake-item">
              <div class="mistake-item-main">
                <span>{{ item.errorType }}</span>
                <strong>{{ item.questTitle }}</strong>
                <p>{{ item.message }}</p>
                <p v-if="item.nextStep" class="mistake-next-step">{{ item.nextStep }}</p>
                <small>{{ item.concept }} · {{ formatDate(item.createdAt) }}</small>
              </div>
              <div class="mistake-item-actions">
                <span class="student-count-pill" :class="statusClass(item.reviewStatus)">
                  {{ statusLabel(item.reviewStatus) }}
                </span>
                <button class="ghost-button" type="button" :disabled="retryingId === item.submissionId" @click="retry(item)">
                  <RotateCcw aria-hidden="true" />
                  {{ retryingId === item.submissionId ? '准备中' : '重练' }}
                </button>
                <RouterLink class="primary-button" :to="`/learn?questId=${item.questId}`">
                  去关卡
                </RouterLink>
              </div>
            </article>
          </div>
          <div v-else class="student-empty-inline">
            当前筛选下没有错题。可以回到闯关继续挑战，新的复盘记录会自动出现在这里。
          </div>
        </section>
      </section>
    </template>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { LogOut, RotateCcw } from 'lucide-vue-next'
import { studentApi } from '../api'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const mistakeBook = ref(null)
const loading = ref(false)
const error = ref('')
const retryingId = ref(null)
const activeConcept = ref(typeof route.query.concept === 'string' ? route.query.concept : '')
const emptySummary = {
  pendingCount: 0,
  retriedCount: 0,
  masteredCount: 0,
  todaySuggestedCount: 0,
  topConcept: '',
  masteryRate: 0
}

const mistakeSummary = computed(() => ({
  ...emptySummary,
  ...(mistakeBook.value?.summary || {})
}))

const weakConcepts = computed(() => mistakeBook.value?.weakConcepts || [])

const filteredMistakes = computed(() => {
  const mistakes = mistakeBook.value?.mistakes || []
  if (!activeConcept.value) {
    return mistakes
  }
  return mistakes.filter((item) => item.concept === activeConcept.value)
})

onMounted(loadMistakes)

async function loadMistakes() {
  loading.value = true
  error.value = ''
  try {
    mistakeBook.value = await studentApi.mistakes()
  } catch (err) {
    error.value = err.message || '错题本加载失败'
  } finally {
    loading.value = false
  }
}

async function retry(item) {
  retryingId.value = item.submissionId
  error.value = ''
  try {
    const result = await studentApi.retryMistake(item.submissionId)
    router.push(result.retryPath || `/learn?questId=${item.questId}`)
  } catch (err) {
    error.value = err.message || '重练入口准备失败'
  } finally {
    retryingId.value = null
  }
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function statusLabel(status) {
  return {
    PENDING: '待复盘',
    RETRIED: '已重练',
    MASTERED: '已掌握'
  }[status] || '待复盘'
}

function statusClass(status) {
  return {
    high: status === 'PENDING',
    medium: status === 'RETRIED',
    low: status === 'MASTERED'
  }
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
