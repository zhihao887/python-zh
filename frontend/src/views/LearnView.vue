<template>
  <main class="learn-page">
    <aside class="learn-map">
      <RouterLink class="brand-link learn-brand" to="/">
        <span class="brand-mark">Py</span>
        <span>Python 闯关舱</span>
      </RouterLink>

      <section class="pilot-card">
        <p class="eyebrow">🚀 今日任务</p>
        <h1>{{ home?.username || 'Python Explorer' }}</h1>
        <div class="progress-meter">
          <span :style="{ width: `${progressPercent}%` }"></span>
        </div>
        <p class="pilot-stats">✨ {{ completedQuests }} / {{ totalQuests }} 关完成 · ⭐ {{ totalStars }} 星</p>
      </section>

      <section class="module-list" aria-label="关卡地图">
        <article
          v-for="module in modules"
          :key="module.code"
          class="module-card"
          :class="{ active: module.code === activeModuleCode, collapsed: !isModuleExpanded(module) }"
        >
          <button
            class="module-card-head module-toggle"
            type="button"
            :aria-expanded="isModuleExpanded(module)"
            @click="toggleModule(module.code)"
          >
            <span class="module-dot" :style="{ backgroundColor: module.accentColor }"></span>
            <div>
              <strong>{{ module.title }}</strong>
              <small>{{ module.completedQuests }}/{{ module.totalQuests }} 已完成</small>
            </div>
            <ChevronDown class="module-toggle-icon" aria-hidden="true" />
          </button>
          <Transition name="module-slide">
            <div v-show="isModuleExpanded(module)" class="quest-path">
            <button
              v-for="quest in module.quests"
              :key="quest.id"
              class="quest-node"
              :class="[quest.status.toLowerCase(), { active: quest.id === currentQuest?.id }]"
              type="button"
              :disabled="quest.status === 'LOCKED'"
              @click="selectQuest(quest.id)"
            >
              <span class="quest-status-emoji">{{ questStatusEmoji(quest.status) }}</span>
              <span>{{ quest.title }}</span>
              <small>{{ quest.concept }}</small>
            </button>
            </div>
          </Transition>
        </article>
      </section>
    </aside>

    <header class="public-nav">
      <div class="brand-link">
        <span class="brand-mark">Py</span>
        <span>闯关学习</span>
      </div>

      <nav class="public-nav-actions" aria-label="主导航">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink v-if="auth.canAccessTeacherDashboard" class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/student/mistakes">错题本</RouterLink>
        <RouterLink class="ghost-button" to="/student/growth">成长档案</RouterLink>
        <RouterLink class="ghost-button" to="/practice">练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/resources">资源展示</RouterLink>
        <RouterLink class="ghost-button" to="/chat">自由问答</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <LogOut aria-hidden="true" />
          退出
        </button>
      </nav>
    </header>

    <section class="quest-workspace">

      <p v-if="error" class="form-error">{{ error }}</p>

      <div v-if="loading" class="empty-state learn-loading">正在启动学习舱...</div>

      <template v-else-if="currentQuest">
        <section class="quest-action-bar" aria-label="关卡操作">
          <div class="quest-action-copy">
            <span>当前挑战</span>
            <strong>{{ currentQuest.title }}</strong>
          </div>
          <div class="quest-action-status" :class="{ success: feedback?.passed, error: lastRun?.errorMessage }">
            <CheckCircle2 v-if="feedback?.passed" aria-hidden="true" />
            <AlertTriangle v-else-if="lastRun?.errorMessage" aria-hidden="true" />
            <Sparkles v-else aria-hidden="true" />
            <span v-if="submitting">正在提交...</span>
            <span v-else-if="running">正在运行...</span>
            <span v-else-if="feedback?.passed">已过关，{{ currentQuest.stars }} 星</span>
            <span v-else-if="lastRun?.errorMessage">运行有错误</span>
            <span v-else>写完代码后可直接提交</span>
          </div>
          <div class="quest-action-buttons">
            <button class="ghost-button" type="button" :disabled="running || submitting" @click="runCode">
              <Play aria-hidden="true" />
              {{ running ? '运行中...' : '运行' }}
            </button>
            <button class="primary-button action-submit" type="button" :disabled="running || submitting" @click="submitCode">
              <Rocket aria-hidden="true" />
              {{ submitting ? '提交中...' : '提交闯关' }}
            </button>
          </div>
        </section>

        <section class="quest-brief">
          <div>
            <span class="quest-chip">{{ currentQuest.moduleTitle }}</span>
            <h1>{{ currentQuest.story }}</h1>
            <p>{{ currentQuest.objective }}</p>
          </div>
          <div class="quest-score-card">
            <Trophy aria-hidden="true" />
            <strong>{{ currentQuest.xpReward }} XP</strong>
            <span>{{ statusLabel(currentQuest.status) }} · {{ currentQuest.stars }} 星</span>
          </div>
        </section>

        <section class="code-stage">
          <div class="editor-panel">
            <div class="panel-toolbar">
              <div>
                <strong>Python 编辑器</strong>
                <span>{{ currentQuest.concept }}</span>
              </div>
              <button class="ghost-button" type="button" @click="resetCode">重置代码</button>
            </div>
            <PythonCodeEditor v-model="code" />
          </div>

          <aside class="run-panel">
            <div class="panel-toolbar">
              <div>
                <strong>运行反馈</strong>
              </div>
              <span v-if="lastRun?.durationMs" class="run-time">{{ lastRun.durationMs }}ms</span>
            </div>

            <div
              class="output-box"
              :class="{
                idle: !lastRun,
                error: Boolean(lastRun?.errorMessage),
                success: Boolean(lastRun && !lastRun.errorMessage)
              }"
            >
              <div v-if="lastRun?.errorMessage" class="output-result">
                <div class="output-state-head">
                  <AlertTriangle aria-hidden="true" />
                  <strong>运行出错</strong>
                </div>
                <pre>{{ lastRun.errorMessage }}</pre>
              </div>
              <div v-else-if="lastRun" class="output-result">
                <div class="output-state-head">
                  <CheckCircle2 aria-hidden="true" />
                  <strong>运行成功</strong>
                </div>
                <pre v-if="lastRun.output">{{ lastRun.output }}</pre>
                <p v-else class="output-empty-line">程序已执行完成，没有控制台输出。</p>
              </div>
              <div v-else class="output-empty">
                <Play aria-hidden="true" />
                <strong>等待运行</strong>
                <span>点击上方“运行”后，这里会展示输出结果或错误信息。</span>
              </div>
            </div>

            <div v-if="feedback" class="feedback-card" :class="{ success: feedback.passed }">
              <CheckCircle2 v-if="feedback.passed" aria-hidden="true" />
              <AlertTriangle v-else aria-hidden="true" />
              <div>
                <strong>{{ feedback.passed ? '过关成功' : '继续调整' }}</strong>
                <p>{{ feedback.validationMessage }}</p>
                <div v-if="feedback.passed" class="reward-strip">
                  <span>+{{ successReward.xp }} XP</span>
                  <span>{{ feedback.stars }} 星</span>
                  <span v-if="feedback.awardedAchievements?.length">{{ feedback.awardedAchievements.length }} 枚新徽章</span>
                  <RouterLink v-if="nextQuestPath" :to="nextQuestPath">下一关</RouterLink>
                </div>
              </div>
            </div>
          </aside>
        </section>
      </template>

      <div v-else class="empty-state">暂无可用关卡</div>
    </section>

    <aside class="coach-panel">
      <section class="coach-card">
        <div class="panel-heading">
          <p class="eyebrow">AI 提示教练</p>
          <h2>先试一步，再看提示</h2>
        </div>
        <button class="primary-button coach-button" type="button" :disabled="!currentQuest || hinting" @click="askHint">
          <Lightbulb aria-hidden="true" />
          {{ hinting ? '正在看你的代码...' : `给我一点提示 (${currentQuest?.hintsUsed || 0})` }}
        </button>
        <article v-if="hint" class="hint-card">
          <strong>{{ hint.title }}</strong>
          <p>{{ hint.hint }}</p>
          <span>{{ hint.nextStep }}</span>
        </article>
        <p v-else class="muted">我会先看你的代码和运行结果，只提醒最值得检查的一小步。</p>
      </section>

      <section class="coach-card">
        <div class="panel-heading">
          <p class="eyebrow">徽章墙</p>
          <h2>{{ badges.length }} 枚徽章</h2>
        </div>
        <div class="badge-grid">
          <article v-for="badge in badges" :key="badge.code" class="badge-card" :style="{ '--badge-color': badge.color }">
            <Award aria-hidden="true" />
            <strong>{{ badge.title }}</strong>
            <span>{{ badge.description }}</span>
          </article>
          <p v-if="badges.length === 0" class="muted">完成第一关后会点亮第一枚徽章。</p>
        </div>
      </section>

      <section v-if="awardedBadges.length" class="coach-card awarded-card">
        <Sparkles aria-hidden="true" />
        <div>
          <strong>新徽章已点亮</strong>
          <p>{{ awardedBadges.map((badge) => badge.title).join('、') }}</p>
        </div>
      </section>
    </aside>
  </main>
</template>

<script setup>
import {
  AlertTriangle,
  Award,
  ChevronDown,
  CheckCircle2,
  Lightbulb,
  LogOut,
  Play,
  Rocket,
  Sparkles,
  Trophy
} from 'lucide-vue-next'
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { learningApi } from '../api'
import PythonCodeEditor from '../components/learning/PythonCodeEditor.vue'
import { PythonRunner } from '../services/pythonRunner'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const runner = new PythonRunner()

const home = ref(null)
const modules = ref([])
const currentQuest = ref(null)
const code = ref('')
const lastRun = ref(null)
const feedback = ref(null)
const hint = ref(null)
const awardedBadges = ref([])
const expandedModuleCode = ref(null)
const loading = ref(false)
const running = ref(false)
const submitting = ref(false)
const hinting = ref(false)
const error = ref('')

const totalQuests = computed(() => home.value?.totalQuests || 0)
const completedQuests = computed(() => home.value?.completedQuests || 0)
const totalStars = computed(() => home.value?.totalStars || 0)
const badges = computed(() => home.value?.achievements || [])
const activeModuleCode = computed(() => moduleCodeByQuestId(currentQuest.value?.id))
const progressPercent = computed(() => {
  if (!totalQuests.value) {
    return 0
  }
  return Math.round((completedQuests.value / totalQuests.value) * 100)
})
const successReward = computed(() => {
  const xp = Number(currentQuest.value?.xpReward || 0) + Number(feedback.value?.stars || 0) * 35
  return { xp }
})
const nextQuestPath = computed(() => {
  const nextId = feedback.value?.unlockedQuestIds?.[0] || nextPlayableQuestId()
  return nextId ? `/learn?questId=${nextId}` : '/student/dashboard'
})

const starterCodeOverrides = {
  'basics-name-badge': '# 输出第一行\nprint("...")\n# 输出第二行\nprint("...")\n',
  'basics-variable-box': 'stars = 0\nprint(f"I collected {stars} stars")\n',
  'basics-string-combine': 'word = "..."\nlevel = 0\nprint(f"{word}-{level}")\n',
  'conditions-score-gate': 'score = 86\nif score >= 0:\n    print("...")\nelse:\n    print("Try again")\n',
  'conditions-weather-choice': 'weather = "rain"\nif weather == "...":\n    print("...")\nelse:\n    print("Enjoy sunshine")\n',
  'conditions-number-signal': 'number = -3\nif number > 0:\n    print("Positive")\nelif number < 0:\n    print("...")\nelse:\n    print("Zero")\n',
  'loops-countdown': 'for number in range(...):\n    print(number)\nprint("...")\n',
  'loops-star-tower': 'for level in range(1, 4):\n    print("*" * ...)\n',
  'loops-list-patrol': 'items = ["book", "pen", "snack"]\nfor item in items:\n    print(...)\n',
  'functions-greeting': 'def greet(name):\n    print(f"Hello, ...!")\n\ngreet("Ada")\n',
  'functions-double': 'def double(number):\n    return number\n\nprint(double(6))\n',
  'functions-score-list': 'def total(scores):\n    result = 0\n    for score in scores:\n        result = result\n    return result\n\nprint(total([8, 9, 10]))\n'
}

onMounted(async () => {
  await loadHome()
})

watch(
  () => route.query.questId,
  async (questId) => {
    const id = Number(questId)
    if (id && currentQuest.value?.id !== id) {
      await selectQuest(id)
    }
  }
)

onBeforeUnmount(() => {
  runner.dispose()
})

async function loadHome(keepQuest = false) {
  loading.value = true
  error.value = ''
  try {
    const result = await learningApi.home()
    home.value = result
    modules.value = result.modules || []
    if (!keepQuest) {
      const requestedQuestId = Number(route.query.questId)
      const nextQuestId = requestedQuestId || result.recommendedQuest?.id || firstPlayableQuestId()
      if (nextQuestId) {
        await selectQuest(nextQuestId)
      }
    }
  } catch (err) {
    error.value = err.message || '学习数据加载失败'
  } finally {
    loading.value = false
  }
}

function firstPlayableQuestId() {
  for (const module of modules.value) {
    const quest = module.quests?.find((item) => item.status !== 'LOCKED')
    if (quest) {
      return quest.id
    }
  }
  return null
}

function nextPlayableQuestId() {
  let useNext = false
  for (const module of modules.value) {
    for (const quest of module.quests || []) {
      if (useNext && quest.status !== 'LOCKED') {
        return quest.id
      }
      if (quest.id === currentQuest.value?.id) {
        useNext = true
      }
    }
  }
  return firstPlayableQuestId()
}

function moduleCodeByQuestId(questId) {
  if (!questId) {
    return null
  }
  return modules.value.find((module) => module.quests?.some((quest) => quest.id === questId))?.code || null
}

function isModuleExpanded(module) {
  return expandedModuleCode.value === module.code
}

function toggleModule(moduleCode) {
  expandedModuleCode.value = expandedModuleCode.value === moduleCode ? activeModuleCode.value : moduleCode
}

async function selectQuest(questId) {
  error.value = ''
  feedback.value = null
  hint.value = null
  awardedBadges.value = []
  try {
    const moduleCode = moduleCodeByQuestId(questId)
    if (moduleCode) {
      expandedModuleCode.value = moduleCode
    }
    currentQuest.value = await learningApi.quest(questId)
    code.value = starterCodeForQuest(currentQuest.value)
    lastRun.value = null
  } catch (err) {
    error.value = err.message || '关卡加载失败'
  }
}

async function runCode() {
  lastRun.value = await runCurrentCode()
}

async function runCurrentCode() {
  running.value = true
  error.value = ''
  try {
    return await runner.run(code.value)
  } catch (err) {
    return {
      output: '',
      errorMessage: err.message || '运行失败',
      durationMs: 0
    }
  } finally {
    running.value = false
  }
}

async function submitCode() {
  if (!currentQuest.value) {
    return
  }
  submitting.value = true
  error.value = ''
  feedback.value = null
  awardedBadges.value = []
  const runResult = await runCurrentCode()
  lastRun.value = runResult
  try {
    const result = await learningApi.submit(currentQuest.value.id, {
      code: code.value,
      output: runResult.output,
      errorMessage: runResult.errorMessage,
      durationMs: runResult.durationMs,
      clientPassed: false
    })
    feedback.value = result
    awardedBadges.value = result.awardedAchievements || []
    await loadHome(true)
    currentQuest.value = await learningApi.quest(currentQuest.value.id)
  } catch (err) {
    error.value = err.message || '提交失败'
  } finally {
    submitting.value = false
  }
}

async function askHint() {
  if (!currentQuest.value) {
    return
  }
  hinting.value = true
  error.value = ''
  try {
    hint.value = await learningApi.hint(currentQuest.value.id, {
      code: code.value,
      output: lastRun.value?.output || '',
      errorMessage: lastRun.value?.errorMessage || ''
    })
    currentQuest.value = {
      ...currentQuest.value,
      hintsUsed: hint.value.hintsUsed
    }
    await loadHome(true)
  } catch (err) {
    error.value = err.message || '提示生成失败'
  } finally {
    hinting.value = false
  }
}

function resetCode() {
  code.value = starterCodeForQuest(currentQuest.value)
  lastRun.value = null
  feedback.value = null
}

function starterCodeForQuest(quest) {
  if (!quest) {
    return ''
  }
  return starterCodeOverrides[quest.code] || quest.starterCode || ''
}

function statusLabel(status) {
  const labels = {
    LOCKED: '未解锁 🔒',
    AVAILABLE: '可挑战 ✨',
    IN_PROGRESS: '挑战中 🎯',
    COMPLETED: '已完成 ✅'
  }
  return labels[status] || status
}

function questStatusEmoji(status) {
  const emojis = {
    LOCKED: '🔒',
    AVAILABLE: '🎮',
    IN_PROGRESS: '🎯',
    COMPLETED: '🏆'
  }
  return emojis[status] || '❓'
}

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
