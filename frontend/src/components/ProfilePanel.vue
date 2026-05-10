<template>
  <aside class="profile-panel">
    <div class="panel-heading">
      <p class="eyebrow">学习画像</p>
      <h2>我的 Python 状态</h2>
    </div>

    <div v-if="loading" class="profile-placeholder">画像加载中...</div>

    <template v-else>
      <section class="profile-summary">
        <span class="status-dot"></span>
        <p>{{ profile?.levelSummary || '开始提问后，系统会逐步形成你的学习画像。' }}</p>
      </section>

      <section class="profile-block">
        <h3>薄弱知识点</h3>
        <div v-if="weaknesses.length" class="tag-list">
          <span v-for="item in weaknesses" :key="item" class="tag tag-warning">{{ item }}</span>
        </div>
        <p v-else class="muted">暂无薄弱点记录</p>
      </section>

      <section class="profile-block">
        <h3>最近学习</h3>
        <div v-if="recentTopics.length" class="tag-list">
          <span v-for="item in recentTopics" :key="item" class="tag tag-info">{{ item }}</span>
        </div>
        <p v-else class="muted">暂无学习主题</p>
      </section>

      <section class="profile-block">
        <h3>下一步建议</h3>
        <ul v-if="nextSteps.length" class="next-list">
          <li v-for="item in nextSteps" :key="item">{{ item }}</li>
        </ul>
        <p v-else class="muted">完成一次纠错后会生成建议</p>
      </section>
    </template>
  </aside>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  profile: {
    type: Object,
    default: null
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const weaknesses = computed(() => props.profile?.weaknesses || [])
const recentTopics = computed(() => props.profile?.recentTopics || [])
const nextSteps = computed(() => props.profile?.suggestedNextSteps || [])
</script>
