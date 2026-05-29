<template>
  <main class="admin-page teacher-dashboard-page">
    <header class="admin-topbar">
      <div>
        <p class="eyebrow">教师端</p>
        <h1>{{ activeTab === 'dashboard' ? '课堂数据看板' : 'AI 出题工作台' }}</h1>
      </div>
      <div class="topbar-actions">
        <RouterLink v-if="auth.isAdmin" class="ghost-button" to="/admin/learning">管理看板</RouterLink>
        <RouterLink class="ghost-button" to="/learn">学生端</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <LogOut aria-hidden="true" />
          退出
        </button>
      </div>
    </header>

    <section class="teacher-ppt-panel" :class="{ 'exercise-mode': activeTab === 'exercise' }">
      <nav class="teacher-tabbar" aria-label="教师端功能切换">
        <button class="teacher-tab" :class="{ active: activeTab === 'dashboard' }" type="button" @click="switchTab('dashboard')">
          <strong>课堂数据</strong>
          <small>正确率、错误与教学建议</small>
        </button>
        <button class="teacher-tab" :class="{ active: activeTab === 'exercise' }" type="button" @click="switchTab('exercise')">
          <strong>AI 出题</strong>
          <small>生成、编辑并发布练习</small>
        </button>
      </nav>

      <template v-if="activeTab === 'dashboard'">
        <p v-if="error" class="form-error">{{ error }}</p>

        <section class="teacher-metrics">
          <article class="metric-card teacher-metric-card metric-students">
            <span>学生数</span>
            <strong>{{ dashboard?.studentCount ?? 0 }}</strong>
            <small>班级学习样本</small>
          </article>
          <article class="metric-card teacher-metric-card metric-active">
            <span>今日活跃</span>
            <strong>{{ dashboard?.activeToday ?? 0 }}</strong>
            <small>{{ activeRateText }}</small>
          </article>
          <article class="metric-card teacher-metric-card metric-accuracy">
            <span>全班均分正确率</span>
            <strong>{{ percent(dashboard?.averageAccuracy) }}</strong>
            <small>{{ accuracyTone }}</small>
          </article>
          <article class="metric-card teacher-metric-card metric-quests">
            <span>题目数</span>
            <strong>{{ dashboard?.totalQuests ?? 0 }}</strong>
            <small>可追踪练习点</small>
          </article>
        </section>

        <div v-if="loading" class="empty-state teacher-loading">正在加载课堂数据...</div>

        <section v-else class="teacher-dashboard-grid">
          <article class="admin-table-wrap teacher-accuracy-panel">
            <div class="table-toolbar">
              <div>
                <strong>每题正确率</strong>
                <span>按至少提交过的学生统计</span>
              </div>
              <button class="ghost-button" type="button" :disabled="loading" @click="loadDashboard">
                <RefreshCcw aria-hidden="true" />
                刷新
              </button>
            </div>

            <table class="admin-table teacher-accuracy-table">
              <thead>
                <tr>
                  <th>题目</th>
                  <th>知识点</th>
                  <th>正确率</th>
                  <th>通过/提交学生</th>
                  <th>失败提交</th>
                  <th>未提交</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in questionAccuracy" :key="item.questId">
                  <td>
                    <strong>{{ item.questTitle }}</strong>
                    <small>{{ item.moduleTitle }}</small>
                  </td>
                  <td>{{ item.concept }}</td>
                  <td>
                    <div class="accuracy-cell">
                      <span>{{ percent(item.accuracyRate) }}</span>
                      <div class="accuracy-track" aria-hidden="true">
                        <i :class="accuracyClass(item.accuracyRate)" :style="{ width: `${item.accuracyRate}%` }"></i>
                      </div>
                    </div>
                  </td>
                  <td>{{ item.passedStudents }}/{{ item.submittedStudents }}</td>
                  <td>{{ item.failedSubmissions }}</td>
                  <td>{{ item.notSubmittedStudents }}</td>
                </tr>
              </tbody>
            </table>

            <div v-if="!questionAccuracy.length" class="empty-state">暂无题目数据</div>
          </article>

          <aside class="teacher-side-stack">
            <article class="admin-table-wrap teacher-suggestion-panel">
              <div class="table-toolbar">
                <strong>AI 教学建议</strong>
                <span>由课堂数据规则生成</span>
              </div>
              <div class="suggestion-list">
                <article
                  v-for="item in teachingSuggestions"
                  :key="`${item.title}-${item.concept || 'all'}`"
                  class="suggestion-item"
                  :class="priorityClass(item.priority)"
                >
                  <span>{{ priorityLabel(item.priority) }}</span>
                  <strong>{{ item.title }}</strong>
                  <p>{{ item.reason }}</p>
                  <small>{{ item.nextStep }}</small>
                </article>
              </div>
            </article>

            <article class="admin-table-wrap teacher-error-panel">
              <div class="table-toolbar">
                <strong>高频错误</strong>
                <span>按未通过提交聚合</span>
              </div>
              <div class="error-list">
                <article v-for="item in frequentErrors" :key="`${item.errorType}-${item.questTitle}-${item.message}`" class="error-item">
                  <div>
                    <strong>{{ item.errorType }}</strong>
                    <span>{{ item.count }} 次</span>
                  </div>
                  <p>{{ item.message }}</p>
                  <small>{{ item.questTitle }} · {{ item.concept }} · {{ formatDate(item.latestAt) }}</small>
                </article>
                <p v-if="!frequentErrors.length" class="muted">暂时没有高频错误。</p>
              </div>
            </article>
          </aside>
        </section>
      </template>

      <section v-else class="teacher-ai-workspace">
        <p v-if="exerciseError" class="form-error">{{ exerciseError }}</p>
        <p v-if="exerciseNotice" class="teacher-ai-status">{{ exerciseNotice }}</p>
        <div class="teacher-ai-flow-panel" aria-label="AI 出题流程">
          <span>1 设定目标</span>
          <span>2 生成草稿</span>
          <span>3 教师审核</span>
          <span>4 发布闯关</span>
        </div>
        <AiExerciseGenerator :loading="generating" @generate="generateExercises" />
        <ExercisePreviewPanel
          :batch="currentBatch"
          :saving="savingExercise"
          :publishing="publishingExercise"
          :notice="exerciseNotice"
          :module-options="moduleOptions"
          @save-item="saveExerciseItem"
          @publish-item="publishExerciseItem"
        />
      </section>
    </section>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { LogOut, RefreshCcw } from 'lucide-vue-next'
import { teacherApi } from '../api'
import AiExerciseGenerator from '../components/teacher/AiExerciseGenerator.vue'
import ExercisePreviewPanel from '../components/teacher/ExercisePreviewPanel.vue'
import { useAuthStore } from '../stores/auth'

const DRAFT_STORAGE_KEY = 'teacher-ai-exercise-drafts'

const router = useRouter()
const auth = useAuthStore()
const activeTab = ref('dashboard')
const dashboard = ref(null)
const loading = ref(false)
const error = ref('')
const exerciseLoaded = ref(false)
const exerciseError = ref('')
const exerciseNotice = ref('')
const currentBatch = ref(null)
const moduleOptions = ref([])
const generating = ref(false)
const savingExercise = ref(false)
const publishingExercise = ref(false)

const questionAccuracy = computed(() => dashboard.value?.questionAccuracy || [])
const frequentErrors = computed(() => dashboard.value?.frequentErrors || [])
const teachingSuggestions = computed(() => dashboard.value?.teachingSuggestions || [])
const weakestQuestion = computed(() => {
  return [...questionAccuracy.value]
    .filter((item) => Number(item.submittedStudents || 0) > 0)
    .sort((a, b) => Number(a.accuracyRate || 0) - Number(b.accuracyRate || 0))[0]
})
const topError = computed(() => {
  return [...frequentErrors.value]
    .sort((a, b) => Number(b.count || 0) - Number(a.count || 0))[0]
})
const topSuggestion = computed(() => {
  return teachingSuggestions.value.find((item) => item.priority === 'HIGH') || teachingSuggestions.value[0]
})
const activeRateText = computed(() => {
  const students = Number(dashboard.value?.studentCount || 0)
  const active = Number(dashboard.value?.activeToday || 0)
  if (!students) {
    return '等待课堂数据'
  }
  return `活跃率 ${Math.round((active / students) * 100)}%`
})
const accuracyTone = computed(() => {
  const accuracy = Number(dashboard.value?.averageAccuracy || 0)
  if (accuracy >= 80) {
    return '整体掌握较稳'
  }
  if (accuracy >= 60) {
    return '适合补一轮练习'
  }
  return '建议优先复盘'
})
const commandTitle = computed(() => {
  if (activeTab.value === 'exercise') {
    return '把课堂目标快速变成可审核、可发布的练习'
  }
  if (weakestQuestion.value) {
    return `当前最需要关注：${weakestQuestion.value.questTitle}`
  }
  return '先看全班状态，再决定下一步讲什么'
})
const commandDescription = computed(() => {
  if (activeTab.value === 'exercise') {
    return '输入知识点、题型、难度和使用场景，先生成教师草稿，再逐题修改后发布到学生闯关。'
  }
  if (weakestQuestion.value) {
    return `这道题当前正确率为 ${percent(weakestQuestion.value.accuracyRate)}，可以结合右侧高频错误和教学建议安排即时讲解。`
  }
  return '看板会汇总正确率、高频错误和建议，让教师在课堂中快速判断共性问题。'
})
const commandCardLabel = computed(() => activeTab.value === 'exercise' ? '工作台状态' : '下一步建议')
const commandCardTitle = computed(() => {
  if (activeTab.value === 'exercise') {
    return currentBatch.value?.items?.length ? `已载入 ${currentBatch.value.items.length} 道草稿` : '等待生成练习草稿'
  }
  return topSuggestion.value?.title || topError.value?.errorType || '暂无明显风险'
})
const commandCardText = computed(() => {
  if (activeTab.value === 'exercise') {
    return currentBatch.value?.items?.length
      ? '先检查题干、答案、提示和测试用例，再把编程题发布到学生端。'
      : '建议从本节课的卡点知识点开始，生成少量课堂练习用于即时巩固。'
  }
  return topSuggestion.value?.nextStep || topError.value?.message || '当前没有聚合到需要优先处理的问题。'
})

onMounted(loadDashboard)

async function loadDashboard() {
  loading.value = true
  error.value = ''
  try {
    dashboard.value = await teacherApi.dashboard()
  } catch (err) {
    error.value = err.message || '课堂数据加载失败'
  } finally {
    loading.value = false
  }
}

async function switchTab(tab) {
  activeTab.value = tab
  if (tab === 'exercise' && !exerciseLoaded.value) {
    await loadExerciseWorkspace()
  }
}

async function loadExerciseWorkspace() {
  exerciseLoaded.value = true
  exerciseError.value = ''
  exerciseNotice.value = ''
  try {
    const [modules, batches] = await Promise.all([
      teacherApi.learningModules(),
      teacherApi.exerciseGenerations()
    ])
    moduleOptions.value = modules || []
    if (batches?.length) {
      currentBatch.value = await teacherApi.exerciseGeneration(batches[0].id)
      cacheDraft(currentBatch.value)
    } else {
      currentBatch.value = readCachedDraft()
    }
  } catch (err) {
    currentBatch.value = readCachedDraft()
    exerciseError.value = currentBatch.value
      ? '后端草稿暂时不可用，已恢复本地草稿。'
      : err.message || 'AI 出题工作台加载失败'
  }
}

async function generateExercises(payload) {
  generating.value = true
  exerciseError.value = ''
  exerciseNotice.value = ''
  try {
    currentBatch.value = await teacherApi.generateExercises(payload)
    cacheDraft(currentBatch.value)
    exerciseNotice.value = `已生成 ${currentBatch.value?.items?.length || 0} 道草稿题。请逐题检查，编程题保存后可发布到学生闯关。`
    if (currentBatch.value?.source !== 'AI') {
      exerciseError.value = '当前真实 AI 未生成可用题目，系统已切换为本地模板占位草稿。请先修复 AI 鉴权/模型配置后再生成正式题目。'
    }
  } catch (err) {
    currentBatch.value = buildMockBatch(payload)
    cacheDraft(currentBatch.value)
    exerciseNotice.value = '已保存到浏览器本地草稿。后端不可用时，这批题不能发布给学生。'
    exerciseError.value = '后端生成暂时不可用，已使用前端 mock 占位草稿。当前不是 AI 生成结果。'
  } finally {
    generating.value = false
  }
}

async function saveExerciseItem(item) {
  if (!currentBatch.value) {
    return
  }
  savingExercise.value = true
  exerciseError.value = ''
  exerciseNotice.value = ''
  try {
    let saved = item
    if (isPersistedId(item.id)) {
      saved = await teacherApi.updateExerciseItem(item.id, itemPayload(item))
    }
    replaceCurrentItem(saved)
    cacheDraft(currentBatch.value)
    exerciseNotice.value = isPersistedId(item.id)
      ? '草稿已保存到后端，刷新页面后仍可查看和继续编辑。'
      : '草稿已保存到浏览器本地。要发布给学生，请先确保后端生成接口可用后重新生成。'
  } catch (err) {
    replaceCurrentItem(item)
    cacheDraft(currentBatch.value)
    exerciseNotice.value = '已先保存到浏览器本地草稿。'
    exerciseError.value = err.message || '草稿保存失败，已先保存在本地'
  } finally {
    savingExercise.value = false
  }
}

async function publishExerciseItem({ item, moduleId }) {
  if (!currentBatch.value || !isPersistedId(item.id)) {
    exerciseError.value = '本地 mock 草稿需要先保存到后端后才能发布到闯关。'
    return
  }
  publishingExercise.value = true
  exerciseError.value = ''
  exerciseNotice.value = ''
  try {
    const saved = await teacherApi.updateExerciseItem(item.id, itemPayload(item))
    const result = await teacherApi.publishExerciseItem(item.id, { moduleId })
    replaceCurrentItem({
      ...saved,
      publishedQuestId: result.questId,
      publishedAt: new Date().toISOString()
    })
    cacheDraft(currentBatch.value)
    await loadDashboard()
    exerciseNotice.value = `已发布到学生端闯关。学生进入 /learn 后，会在所选模块末尾看到关卡“${result.title}”。`
  } catch (err) {
    exerciseError.value = err.message || '发布到闯关失败'
  } finally {
    publishingExercise.value = false
  }
}

function itemPayload(item) {
  return {
    questionType: item.questionType,
    title: item.title,
    prompt: item.prompt,
    options: item.options || [],
    answer: item.answer,
    analysis: item.analysis,
    hint: item.hint,
    commonMistakes: item.commonMistakes || [],
    starterCode: item.starterCode || '',
    referenceCode: item.referenceCode || '',
    testCases: item.testCases || [],
    expectedOutput: item.expectedOutput || ''
  }
}

function replaceCurrentItem(item) {
  currentBatch.value = {
    ...currentBatch.value,
    items: (currentBatch.value?.items || []).map((existing) => existing.id === item.id ? { ...existing, ...item } : existing)
  }
}

function cacheDraft(batch) {
  if (!batch) {
    return
  }
  localStorage.setItem(DRAFT_STORAGE_KEY, JSON.stringify({
    ...batch,
    updatedAt: new Date().toISOString()
  }))
}

function readCachedDraft() {
  try {
    const raw = localStorage.getItem(DRAFT_STORAGE_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

function buildMockBatch(payload) {
  const now = new Date().toISOString()
  const variantSeed = Math.floor(Math.random() * 1000)
  const items = Array.from({ length: payload.quantity }, (_, index) => {
    const questionType = payload.questionTypes[index % payload.questionTypes.length]
    return buildMockItem(questionType, payload, index + 1, variantSeed + index)
  })
  return {
    id: `local-${Date.now()}`,
    teacherName: auth.user?.username || 'teacher',
    knowledgePoint: payload.knowledgePoint,
    questionTypes: payload.questionTypes,
    difficulty: payload.difficulty,
    quantity: payload.quantity,
    usageScenario: payload.usageScenario,
    source: 'FALLBACK',
    items,
    createdAt: now,
    updatedAt: now
  }
}

function buildMockItem(questionType, payload, order, variant) {
  const scene = pickVariant(['学习舱', '补给站', '成绩板', '任务清单'], variant)
  const action = pickVariant(['点亮', '记录', '检查', '整理'], variant + 1)
  const sampleText = `${payload.knowledgePoint} ${pickVariant(['ready', 'start', 'ok', 'done'], variant + 2)}`
  const levelText = pickVariant(['Level 1', 'Mission A', `${payload.difficulty} practice`, payload.usageScenario], variant + 3)
  const base = {
    id: `local-${Date.now()}-${order}`,
    batchId: null,
    displayOrder: order,
    questionType,
    title: `${payload.knowledgePoint} ${questionType} ${order}-${variant % 97}`,
    prompt: `用于${payload.usageScenario}：请完成一道关于「${payload.knowledgePoint}」的${payload.difficulty}练习。`,
    options: [],
    answer: '参考答案待编辑',
    analysis: '先拆解题目目标，再对应到 Python 的语法规则。',
    hint: '先完成最小可运行版本，再检查输出是否一致。',
    commonMistakes: ['漏写引号或括号', '输出文本和要求不完全一致'],
    starterCode: '',
    referenceCode: '',
    testCases: [],
    expectedOutput: '',
    publishable: questionType === '编程题',
    publishedQuestId: null,
    publishedAt: null
  }
  if (questionType === '选择题') {
    return {
      ...base,
      options: [`A. print("${sampleText}")`, `B. print ${sampleText}`, `C. echo("${sampleText}")`, `D. console.log("${sampleText}")`],
      answer: 'A',
      prompt: `哪一项能正确让 Python ${action}「${sampleText}」？`
    }
  }
  if (questionType === '填空题') {
    return {
      ...base,
      prompt: `补全代码，让程序输出「${sampleText}」。\nprint(____)`,
      answer: `"${sampleText}"`
    }
  }
  if (questionType === '代码改错题') {
    return {
      ...base,
      prompt: `找出并修正代码错误，让它输出「${sampleText}」：\nprint(${scene})`,
      starterCode: `print(${scene})\n`,
      referenceCode: `print("${sampleText}")\n`,
      answer: `print("${sampleText}")`,
      expectedOutput: sampleText,
      testCases: [{ input: '', expectedOutput: sampleText, description: '修正后应输出目标文本' }]
    }
  }
  return {
    ...base,
    questionType: '编程题',
    prompt: `编写程序，输出两行内容：第一行是「${sampleText}」，第二行是「${levelText}」。`,
    starterCode: '# 输出任务文本\nprint("...")\n# 输出关卡文本\nprint("...")\n',
    referenceCode: `print("${sampleText}")\nprint("${levelText}")\n`,
    answer: `${sampleText}\n${levelText}`,
    expectedOutput: `${sampleText}\n${levelText}`,
    testCases: [{ input: '', expectedOutput: `${sampleText}\n${levelText}`, description: payload.usageScenario }]
  }
}

function isPersistedId(value) {
  return typeof value === 'number' || /^\d+$/.test(String(value))
}

function pickVariant(values, index) {
  return values[Math.abs(index) % values.length]
}

function percent(value) {
  return `${Number(value || 0).toFixed(1)}%`
}

function accuracyClass(value) {
  if (value >= 80) {
    return 'high'
  }
  if (value >= 50) {
    return 'medium'
  }
  return 'low'
}

function priorityClass(priority) {
  return {
    'priority-high': priority === 'HIGH',
    'priority-medium': priority === 'MEDIUM',
    'priority-low': priority === 'LOW'
  }
}

function priorityLabel(priority) {
  const labels = {
    HIGH: '重点',
    MEDIUM: '关注',
    LOW: '观察'
  }
  return labels[priority] || '建议'
}

function formatDate(value) {
  return value ? new Date(value).toLocaleString() : '-'
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
