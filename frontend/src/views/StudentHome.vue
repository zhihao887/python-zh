<template>
  <div class="app-shell">
    <header class="public-nav">
      <div class="brand-link">
        <span class="brand-mark">Py</span>
        <span>自由问答</span>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink v-if="auth.canAccessTeacherDashboard" class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/student/mistakes">错题本</RouterLink>
        <RouterLink class="ghost-button" to="/student/growth">成长档案</RouterLink>
        <RouterLink class="ghost-button" to="/resources">资源展示</RouterLink>
        <RouterLink class="ghost-button" to="/practice">练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M16 17l5-5-5-5M21 12H9M13 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8" />
          </svg>
          退出
        </button>
      </div>
    </header>

    <ConversationList
      :sessions="sessions"
      :current-session-id="currentSessionId"
      :loading="loadingSessions"
      @select="loadSession"
      @new="startNewSession"
    />

    <main class="workspace">
      <section class="message-list-panel">
        <div class="message-list" ref="messageListEl">
          <div v-if="messages.length === 0" class="welcome-state">
            <p class="eyebrow">开始学习</p>
            <h2>贴一段代码，或者直接问一个 Python 问题。</h2>
          </div>

          <article
            v-for="message in messages"
            :key="message.id || `${message.role}-${message.createdAt}-${message.content}`"
            class="message"
            :class="message.role === 'assistant' ? 'assistant' : 'user'"
          >
            <div class="message-avatar">{{ message.role === 'assistant' ? 'AI' : '我' }}</div>
            <div class="message-bubble">
              <div v-if="message.role === 'assistant' && (message.agentType || message.intent)" class="message-meta-row">
                <span v-if="message.agentType" class="agent-pill">{{ formatAgentType(message.agentType) }}</span>
                <span v-if="message.intent" class="intent-label">{{ formatIntent(message.intent) }}</span>
              </div>

              <div v-if="message.role === 'assistant' && hasDetail(message.detail)" class="assistant-detail">
                <h3 v-if="message.detail.title" class="detail-title">{{ message.detail.title }}</h3>
                <p v-if="message.detail.summary" class="detail-summary">{{ message.detail.summary }}</p>

                <section
                  v-for="(section, index) in normalizedSections(message.detail)"
                  :key="`${section.heading || 'section'}-${index}`"
                  class="detail-section"
                >
                  <h4 v-if="section.heading">{{ section.heading }}</h4>
                  <p v-if="section.content">{{ section.content }}</p>
                  <ul v-if="Array.isArray(section.items) && section.items.length" class="detail-list">
                    <li v-for="item in section.items" :key="item">{{ item }}</li>
                  </ul>
                  <pre v-if="section.code" class="code-block"><code>{{ section.code }}</code></pre>
                </section>

                <section v-if="normalizedNextSteps(message.detail).length" class="detail-section">
                  <h4>下一步</h4>
                  <ul class="detail-list">
                    <li v-for="item in normalizedNextSteps(message.detail)" :key="item">{{ item }}</li>
                  </ul>
                </section>

                <pre v-if="message.detail.code && !hasSectionCode(message.detail)" class="code-block"><code>{{ message.detail.code }}</code></pre>
              </div>

              <p v-else class="message-content">{{ message.content }}</p>
              <pre v-if="message.code" class="code-block"><code>{{ message.code }}</code></pre>
              <pre v-if="message.errorMessage" class="error-block"><code>{{ message.errorMessage }}</code></pre>
            </div>
          </article>

          <article v-if="sending" class="message assistant">
            <div class="message-avatar">AI</div>
            <div class="message-bubble">
              <p class="message-content">正在分析...</p>
            </div>
          </article>
        </div>
      </section>

      <div
        class="workspace-resizer"
        @mousedown="startWorkspaceResize"
        title="拖动调整上下高度"
      >
        <span></span>
      </div>

      <section class="composer-panel">
        <form class="composer composer-fixed" @submit.prevent="sendMessage">
          <div class="composer-body" :class="{ 'code-review': form.mode === 'CODE_REVIEW' }">
            <div class="mode-tabs" role="tablist" aria-label="提问模式">
              <button :class="{ active: form.mode === 'CHAT' }" type="button" @click="form.mode = 'CHAT'">普通提问</button>
              <button :class="{ active: form.mode === 'CODE_REVIEW' }" type="button" @click="form.mode = 'CODE_REVIEW'">代码纠错</button>
            </div>

            <textarea
              v-model.trim="form.naturalLanguage"
              class="question-input"
              rows="5"
              placeholder="输入你的 Python 问题..."
              required
            ></textarea>

            <div v-if="form.mode === 'CODE_REVIEW'" class="code-grid">
              <label>
                <span>代码</span>
                <textarea v-model="form.code" rows="8" spellcheck="false" placeholder="粘贴需要分析的 Python 代码"></textarea>
              </label>
              <label>
                <span>报错信息</span>
                <textarea v-model="form.errorMessage" rows="8" spellcheck="false" placeholder="粘贴 Traceback 或错误提示"></textarea>
              </label>
            </div>
          </div>

          <p v-if="error" class="form-error">{{ error }}</p>

          <div class="composer-actions">
            <span class="composer-hint">{{ form.mode === 'CODE_REVIEW' ? '会提交问题、代码和报错给 agent' : '会提交自然语言问题给 agent' }}</span>
            <button class="primary-button" type="submit" :disabled="sending">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
              </svg>
              {{ sending ? '发送中...' : '发送' }}
            </button>
          </div>
        </form>
      </section>
    </main>

    <ProfilePanel :profile="profile" :loading="loadingProfile" />
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import ConversationList from '../components/ConversationList.vue'
import ProfilePanel from '../components/ProfilePanel.vue'
import { chatApi, profileApi } from '../api'
import { useAuthStore } from '../stores/auth'

const COMPOSER_HEIGHT_STORAGE_KEY = 'python-beginner-ai-assistant:composer-height'
const DEFAULT_COMPOSER_HEIGHT = 268
const MIN_COMPOSER_HEIGHT = 220
const WORKSPACE_STORAGE_KEY = 'python-beginner-ai-assistant:workspace-split'
const DEFAULT_SPLIT_RATIO = 0.5

const router = useRouter()
const auth = useAuthStore()
const sessions = ref([])
const messages = ref([])
const profile = ref(null)
const currentSessionId = ref('')
const loadingSessions = ref(false)
const loadingProfile = ref(false)
const sending = ref(false)
const error = ref('')
const messageListEl = ref(null)
const composerHeight = ref(DEFAULT_COMPOSER_HEIGHT)
const splitRatio = ref(DEFAULT_SPLIT_RATIO)
const form = reactive({
  mode: 'CHAT',
  naturalLanguage: '',
  code: '',
  errorMessage: ''
})

const resizeState = {
  active: false,
  startY: 0,
  startHeight: DEFAULT_COMPOSER_HEIGHT
}

const workspaceResizeState = {
  active: false,
  startY: 0,
  startRatio: DEFAULT_SPLIT_RATIO
}

const currentTitle = computed(() => {
  const session = sessions.value.find((item) => item.sessionId === currentSessionId.value)
  return session?.title || '新的学习会话'
})

const composerStyle = computed(() => ({
  '--composer-height': `${composerHeight.value}px`
}))

const workspaceStyle = computed(() => ({
  '--split-ratio': splitRatio.value
}))

onMounted(async () => {
  composerHeight.value = getInitialComposerHeight()
  splitRatio.value = getInitialSplitRatio()
  window.addEventListener('resize', syncComposerHeight)
  await Promise.all([refreshSessions(), refreshProfile()])
  nextTick(() => applySplitRatio())
})

onBeforeUnmount(() => {
  stopComposerResize()
  stopWorkspaceResize()
  window.removeEventListener('resize', syncComposerHeight)
})

async function refreshSessions() {
  loadingSessions.value = true
  try {
    sessions.value = await chatApi.sessions()
  } catch (err) {
    error.value = err.message || '历史会话加载失败'
  } finally {
    loadingSessions.value = false
  }
}

async function refreshProfile() {
  loadingProfile.value = true
  try {
    profile.value = await profileApi.me()
  } catch {
    profile.value = null
  } finally {
    loadingProfile.value = false
  }
}

async function loadSession(sessionId) {
  error.value = ''
  currentSessionId.value = sessionId
  try {
    const detail = await chatApi.session(sessionId)
    messages.value = normalizeMessages(detail.messages || [])
    await scrollToBottom()
  } catch (err) {
    error.value = err.message || '会话加载失败'
  }
}

function startNewSession() {
  currentSessionId.value = ''
  messages.value = []
  error.value = ''
  form.mode = 'CHAT'
  form.naturalLanguage = ''
  form.code = ''
  form.errorMessage = ''
}

function normalizeMessages(items) {
  return items.map((message) => ({
    ...message,
    detail: normalizeDetail(message.detail)
  }))
}

function normalizeDetail(detail) {
  if (!detail || typeof detail !== 'object') {
    return null
  }
  return {
    title: detail.title || '',
    summary: detail.summary || '',
    sections: Array.isArray(detail.sections) ? detail.sections : [],
    keyPoints: Array.isArray(detail.keyPoints) ? detail.keyPoints : [],
    nextSteps: Array.isArray(detail.nextSteps) ? detail.nextSteps : [],
    code: detail.code || ''
  }
}

function hasDetail(detail) {
  if (!detail) {
    return false
  }
  return Boolean(
    detail.title ||
      detail.summary ||
      detail.code ||
      normalizedSections(detail).length ||
      normalizedNextSteps(detail).length
  )
}

function normalizedSections(detail) {
  return Array.isArray(detail?.sections) ? detail.sections : []
}

function normalizedNextSteps(detail) {
  return Array.isArray(detail?.nextSteps) ? detail.nextSteps : []
}

function hasSectionCode(detail) {
  return normalizedSections(detail).some((section) => Boolean(section?.code))
}

function formatAgentType(agentType) {
  const labels = {
    qa: '问答',
    debug: '调试',
    hint: '提示',
    personalized: '个性化'
  }
  return labels[agentType] || agentType
}

function formatIntent(intent) {
  const labels = {
    learning_qa: '学习问答',
    code_debug: '代码纠错',
    exercise_hint: '练习提示',
    personalized_summary: '学习总结'
  }
  return labels[intent] || intent
}

async function sendMessage() {
  if (!form.naturalLanguage || sending.value) {
    return
  }

  error.value = ''
  sending.value = true
  const request = {
    sessionId: currentSessionId.value || null,
    mode: form.mode,
    naturalLanguage: form.naturalLanguage,
    code: form.mode === 'CODE_REVIEW' ? form.code : '',
    errorMessage: form.mode === 'CODE_REVIEW' ? form.errorMessage : ''
  }

  messages.value.push({
    id: `local-${Date.now()}`,
    role: 'user',
    content: form.naturalLanguage,
    code: request.code,
    errorMessage: request.errorMessage,
    createdAt: new Date().toISOString()
  })
  await scrollToBottom()

  try {
    const response = await chatApi.send(request)
    currentSessionId.value = response.sessionId || currentSessionId.value
    if (Array.isArray(response.messages) && response.messages.length > 0) {
      messages.value = normalizeMessages(response.messages)
    } else {
      messages.value.push({
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.answer || 'agent 已返回，但没有提供 answer 字段。',
        createdAt: new Date().toISOString(),
        agentType: response.agentType || null,
        intent: response.intent || null,
        detail: normalizeDetail(response.detail)
      })
    }
    form.naturalLanguage = ''
    form.code = ''
    form.errorMessage = ''
    await Promise.all([refreshSessions(), refreshProfile()])
    await scrollToBottom()
  } catch (err) {
    error.value = err.message || '发送失败'
  } finally {
    sending.value = false
  }
}

async function scrollToBottom() {
  await nextTick()
  if (messageListEl.value) {
    messageListEl.value.scrollTop = messageListEl.value.scrollHeight
  }
}

function startComposerResize(event) {
  if (event.button !== 0) {
    return
  }

  resizeState.active = true
  resizeState.startY = event.clientY
  resizeState.startHeight = composerHeight.value

  window.addEventListener('mousemove', handleComposerResize)
  window.addEventListener('mouseup', stopComposerResize)
  document.body.style.userSelect = 'none'
}

function handleComposerResize(event) {
  if (!resizeState.active) {
    return
  }

  const delta = resizeState.startY - event.clientY
  composerHeight.value = clampComposerHeight(resizeState.startHeight + delta)
}

function stopComposerResize() {
  if (!resizeState.active) {
    return
  }

  resizeState.active = false
  persistComposerHeight(composerHeight.value)
  window.removeEventListener('mousemove', handleComposerResize)
  window.removeEventListener('mouseup', stopComposerResize)
  document.body.style.userSelect = ''
}

function syncComposerHeight() {
  composerHeight.value = clampComposerHeight(composerHeight.value)
  persistComposerHeight(composerHeight.value)
}

function getInitialComposerHeight() {
  const storedValue = window.localStorage.getItem(COMPOSER_HEIGHT_STORAGE_KEY)
  if (!storedValue) {
    return clampComposerHeight(DEFAULT_COMPOSER_HEIGHT)
  }

  const parsedValue = Number(storedValue)
  if (!Number.isFinite(parsedValue)) {
    return clampComposerHeight(DEFAULT_COMPOSER_HEIGHT)
  }

  return clampComposerHeight(parsedValue)
}

function persistComposerHeight(value) {
  window.localStorage.setItem(COMPOSER_HEIGHT_STORAGE_KEY, String(value))
}

function clampComposerHeight(value) {
  return Math.min(getComposerMaxHeight(), Math.max(MIN_COMPOSER_HEIGHT, value))
}

function getComposerMaxHeight() {
  const viewportLimit = Math.floor(window.innerHeight * 0.54)
  return Math.max(360, viewportLimit)
}

function startWorkspaceResize(event) {
  if (event.button !== 0) return

  workspaceResizeState.active = true
  workspaceResizeState.startY = event.clientY
  workspaceResizeState.startRatio = splitRatio.value

  applySplitRatio()
  window.addEventListener('mousemove', handleWorkspaceResize)
  window.addEventListener('mouseup', stopWorkspaceResize)
  document.body.style.userSelect = 'none'
}

function handleWorkspaceResize(event) {
  if (!workspaceResizeState.active) return

  const workspaceEl = document.querySelector('.workspace')
  if (!workspaceEl) return

  const rect = workspaceEl.getBoundingClientRect()
  const splitY = rect.top + rect.height * splitRatio.value
  const delta = event.clientY - splitY
  const deltaRatio = delta / rect.height
  splitRatio.value = clampSplitRatio(splitRatio.value + deltaRatio)
  applySplitRatio()
}

function applySplitRatio() {
  const workspaceEl = document.querySelector('.workspace')
  if (!workspaceEl) return
  const totalHeight = workspaceEl.offsetHeight
  const messageHeight = Math.round(totalHeight * splitRatio.value)
  const composerHeight = totalHeight - messageHeight
  const messagePanel = workspaceEl.querySelector('.message-list-panel')
  const composerPanel = workspaceEl.querySelector('.composer-panel')
  if (messagePanel) messagePanel.style.height = messageHeight + 'px'
  if (composerPanel) composerPanel.style.height = composerHeight + 'px'
}

function stopWorkspaceResize() {
  if (!workspaceResizeState.active) return

  workspaceResizeState.active = false
  persistSplitRatio(splitRatio.value)
  window.removeEventListener('mousemove', handleWorkspaceResize)
  window.removeEventListener('mouseup', stopWorkspaceResize)
  document.body.style.userSelect = ''
}

function getInitialSplitRatio() {
  const stored = window.localStorage.getItem(WORKSPACE_STORAGE_KEY)
  if (!stored) return DEFAULT_SPLIT_RATIO
  const parsed = Number(stored)
  return Number.isFinite(parsed) ? clampSplitRatio(parsed) : DEFAULT_SPLIT_RATIO
}

function persistSplitRatio(ratio) {
  window.localStorage.setItem(WORKSPACE_STORAGE_KEY, String(ratio))
}

function clampSplitRatio(ratio) {
  return Math.min(0.85, Math.max(0.15, ratio))
}

function logout() {
  auth.logout()
  router.replace('/')
}
</script>
