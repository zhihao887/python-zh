<template>
  <main class="resources-page">
    <header class="resource-topbar">
      <div>
        <p class="eyebrow">学习资源</p>
        <h1>资源展示</h1>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/">首页</RouterLink>
        <RouterLink class="ghost-button" to="/practice">练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/chat">进入学习空间</RouterLink>
        <button class="ghost-button" type="button" @click="logout">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M16 17l5-5-5-5M21 12H9M13 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h8" />
          </svg>
          退出
        </button>
      </div>
    </header>

    <section class="resource-content">
      <div class="resource-tabs" role="tablist" aria-label="资源分类">
        <button
          v-for="category in resourceCategories"
          :key="category"
          :class="{ active: selectedCategory === category }"
          type="button"
          @click="selectCategory(category)"
        >
          {{ category }}
        </button>
      </div>

      <div class="resource-grid">
        <article v-for="resource in filteredResources" :key="resource.id" class="resource-card">
          <div class="resource-media">
            <img v-if="resource.type === 'image'" :src="resource.mediaUrl" :alt="resource.title" />
            <video
              v-else
              controls
              preload="metadata"
              :poster="resource.posterUrl"
              :src="resource.mediaUrl"
            ></video>
          </div>
          <div class="resource-card-body">
            <span class="resource-badge">{{ resource.category }}</span>
            <h2>{{ resource.title }}</h2>
            <p>{{ resource.description }}</p>
          </div>
        </article>
      </div>

      <div v-if="filteredResources.length === 0" class="empty-state">当前分类暂无资源</div>
    </section>
  </main>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { resourceCategories, resources } from '../data/resources'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const selectedCategory = computed(() => {
  const category = route.query.category
  return resourceCategories.includes(category) ? category : '全部'
})

const filteredResources = computed(() => {
  if (selectedCategory.value === '全部') {
    return resources
  }
  return resources.filter((resource) => resource.category === selectedCategory.value)
})

function selectCategory(category) {
  router.replace({
    path: '/resources',
    query: category === '全部' ? {} : { category }
  })
}

function logout() {
  auth.logout()
  router.replace('/')
}
</script>
