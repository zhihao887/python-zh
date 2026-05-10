<template>
  <main class="public-home">
    <header class="public-nav">
      <RouterLink class="brand-link" to="/">
        <span class="brand-mark">Py</span>
        <span>Python 智能学习助手</span>
      </RouterLink>

      <nav class="public-nav-actions" aria-label="主导航">
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/resources">资源展示</RouterLink>
        <RouterLink v-if="auth.isAuthenticated" class="primary-button" to="/learn">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M5 12h14M13 6l6 6-6 6" />
          </svg>
          进入学习
        </RouterLink>
        <RouterLink v-else class="primary-button" to="/login">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3" />
          </svg>
          登录
        </RouterLink>
      </nav>
    </header>

    <section class="home-hero">
      <div class="home-hero-copy">
        <p class="eyebrow">面向 Python 初学者</p>
        <h1>从看懂报错开始，建立自己的编程学习节奏。</h1>
        <p class="home-subtitle">
          结合闯关任务、浏览器内 Python 运行、AI 提示教练和学习徽章，让孩子在一次次小挑战里建立编程信心。
        </p>
        <div class="home-actions">
          <RouterLink class="primary-button" to="/learn">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M21 15a4 4 0 0 1-4 4H7l-4 4V7a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4z" />
            </svg>
            开始学习
          </RouterLink>
          <RouterLink class="ghost-button" to="/learn">进入闯关舱</RouterLink>
          <RouterLink class="ghost-button" to="/resources">查看资源</RouterLink>
        </div>
      </div>

      <div class="home-resource-board" aria-label="资源入口">
        <RouterLink
          v-for="resource in featuredResources"
          :key="resource.id"
          class="home-resource-card"
          :class="resource.type"
          :to="{ path: '/resources', query: { category: resource.category } }"
        >
          <span class="resource-type">{{ resource.type === 'video' ? '视频' : '图片' }}</span>
          <img
            v-if="resource.type === 'image'"
            :src="resource.mediaUrl"
            :alt="resource.title"
          />
          <video
            v-else
            muted
            playsinline
            preload="metadata"
            :poster="resource.posterUrl"
            :src="resource.mediaUrl"
          ></video>
          <div class="home-resource-info">
            <strong>{{ resource.category }}</strong>
            <span>{{ resource.title }}</span>
          </div>
        </RouterLink>
      </div>
    </section>
  </main>
</template>

<script setup>
import { featuredResources } from '../data/resources'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
</script>
