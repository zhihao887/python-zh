<template>
  <main class="public-home">
    <header class="public-nav">
      <RouterLink class="brand-link" to="/">
        <span class="brand-mark">Py</span>
        <span>Python 智能学习助手</span>
      </RouterLink>

      <nav class="public-nav-actions" aria-label="主导航">
        <RouterLink class="ghost-button" to="/practice">🎮 练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/resources">📚 资源展示</RouterLink>
        <RouterLink class="ghost-button" to="/learn">🎯 闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/chat">💬 自由问答</RouterLink>
        <RouterLink v-if="auth.isAuthenticated" class="primary-button" :to="entryPath">
          🚀 进入学习
        </RouterLink>
        <RouterLink v-else class="primary-button" to="/login">
          ✨ 登录开始
        </RouterLink>
      </nav>
    </header>

    <section class="home-hero">
      <div class="home-hero-copy">
        <p class="eyebrow">🌟 面向 Python 初学者</p>
        <h1>从看懂报错开始，建立自己的编程学习节奏。</h1>
        <p class="home-subtitle">
          🎯 结合智能问答、代码纠错、学习画像和练习空间，让初学者能更快定位问题、理解原因并持续练习。
        </p>

        <div class="home-stats">
          <div class="stat-item">
            <span class="stat-icon">🎓</span>
            <span class="stat-number">50+</span>
            <span class="stat-label">学习关卡</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-icon">🏆</span>
            <span class="stat-number">20+</span>
            <span class="stat-label">徽章成就</span>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <span class="stat-icon">💬</span>
            <span class="stat-number">AI</span>
            <span class="stat-label">智能辅导</span>
          </div>
        </div>
      </div>

      <div class="home-resource-board" aria-label="资源入口">
        <RouterLink
          v-for="resource in featuredResources"
          :key="resource.id"
          class="home-resource-card"
          :class="[resource.type, { 'has-poster': resource.posterUrl && resource.type !== 'bilibili' }]"
          :to="{ path: '/resources', query: { category: resource.category } }"
        >
          <span class="resource-type">
            {{ resource.type === 'video' ? '📹 ' : resource.type === 'bilibili' ? '📺 ' : '🖼️ ' }}
            {{ resource.type === 'video' ? '视频' : resource.type === 'bilibili' ? '视频' : '图片' }}
          </span>
          <div class="resource-image-scroll" v-if="resource.type === 'image'">
            <img
              v-for="img in imageAssetsByCategory(resource.category)"
              :key="img.id"
              :src="img.mediaUrl"
              :alt="img.title"
            />
          </div>
          <iframe
            v-else-if="resource.type === 'bilibili'"
            :src="resource.mediaUrl + '&autoplay=0'"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen
            loading="lazy"
            @click="videoState.playingId = resource.id"
          ></iframe>
          <video
            v-else
            :muted="videoState.playingId !== resource.id"
            playsinline
            :preload="videoState.playingId === resource.id ? 'metadata' : 'none'"
            :poster="resource.posterUrl"
            :src="resource.mediaUrl"
            @click="videoState.playingId = resource.id"
          ></video>
          <div class="home-resource-info">
            <span class="resource-badge">✨ {{ resource.category }}</span>
          </div>
        </RouterLink>
      </div>
    </section>
  </main>
</template>

<script setup>
import { computed } from 'vue'
import { featuredResources, resources } from '../data/resources'
import { useAuthStore } from '../stores/auth'
import { videoState } from '../stores/videoStore'

const auth = useAuthStore()

const imageAssetsByCategory = (category) => resources.filter(r => r.type === 'image' && r.category === category)
const entryPath = computed(() => {
  if (auth.isAdmin) {
    return '/admin/learning'
  }
  if (auth.isTeacher) {
    return '/teacher/dashboard'
  }
  return '/student/dashboard'
})
</script>
