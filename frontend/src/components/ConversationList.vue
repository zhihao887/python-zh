<template>
  <aside class="conversation-rail">
    <div class="rail-header">
      <div>
        <p class="eyebrow">Python Tutor</p>
        <h1>学习会话</h1>
      </div>
      <button class="icon-button" type="button" title="新建会话" @click="$emit('new')">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 5v14M5 12h14" />
        </svg>
      </button>
    </div>

    <div class="session-list" aria-label="历史会话">
      <button
        v-for="session in sessions"
        :key="session.sessionId"
        class="session-item"
        :class="{ active: session.sessionId === currentSessionId }"
        type="button"
        @click="$emit('select', session.sessionId)"
      >
        <span class="session-title">{{ session.title || '未命名会话' }}</span>
        <span v-if="session.lastMessage" class="session-preview">{{ session.lastMessage }}</span>
        <span v-if="session.lastAgentType" class="session-agent">{{ formatAgentType(session.lastAgentType) }}</span>
        <span class="session-meta">{{ formatSessionMeta(session) }}</span>
      </button>

      <div v-if="!loading && sessions.length === 0" class="empty-state">
        还没有历史会话
      </div>
      <div v-if="loading" class="empty-state">加载中...</div>
    </div>
  </aside>
</template>

<script setup>
defineProps({
  sessions: {
    type: Array,
    default: () => []
  },
  currentSessionId: {
    type: String,
    default: ''
  },
  loading: {
    type: Boolean,
    default: false
  }
})

defineEmits(['select', 'new'])

function formatSessionMeta(session) {
  const count = session.messageCount ?? 0
  if (!session.updatedAt) {
    return `${count} 条消息`
  }
  return `${new Date(session.updatedAt).toLocaleDateString()} · ${count} 条消息`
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
</script>
