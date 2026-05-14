<template>
  <main class="resources-page">
    <header class="public-nav">
      <div class="brand-link">
        <span class="brand-mark">Py</span>
        <span>资源展示</span>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/">首页</RouterLink>
        <RouterLink class="ghost-button" to="/practice">练习空间</RouterLink>
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/chat">自由问答</RouterLink>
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
        <article v-for="resource in filteredResources" :key="resource.id" class="resource-card" :class="{ 'no-body': !resource.title }">
          <div class="resource-media">
            <img
              v-if="resource.type === 'image'"
              :src="resource.mediaUrl"
              :alt="resource.title"
              @click="openLightbox(resource.mediaUrl)"
            />
            <iframe
              v-else-if="resource.type === 'bilibili'"
              :src="resource.mediaUrl + '&autoplay=0'"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
              loading="lazy"
              @click.prevent="auth.isAuthenticated ? videoState.playingId = resource.id : router.push('/login')"
            ></iframe>
            <video
              v-else
              :muted="videoState.playingId !== resource.id"
              controls
              :preload="videoState.playingId === resource.id ? 'metadata' : 'none'"
              :poster="resource.posterUrl"
              :src="resource.mediaUrl"
              @click.prevent="auth.isAuthenticated ? videoState.playingId = resource.id : router.push('/login')"
            ></video>
          </div>
          <div v-if="resource.title" class="resource-card-body">
            <span class="resource-badge">{{ resource.category }}</span>
          </div>
        </article>
      </div>

      <div v-if="lightboxImage" class="lightbox-overlay" @click="closeLightbox">
        <button class="lightbox-close" type="button" @click="closeLightbox">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M18 6L6 18M6 6l12 12" />
          </svg>
        </button>
        <img :src="lightboxImage" class="lightbox-image" @click.stop />
      </div>

      <div v-if="filteredResources.length === 0" class="empty-state">当前分类暂无资源</div>
    </section>
  </main>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { resourceCategories, resources } from '../data/resources'
import { useAuthStore } from '../stores/auth'
import { videoState } from '../stores/videoStore'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const lightboxImage = ref(null)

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

function openLightbox(url) {
  lightboxImage.value = url
  document.body.style.overflow = 'hidden'
}

function closeLightbox() {
  lightboxImage.value = null
  document.body.style.overflow = ''
}

function logout() {
  auth.logout()
  router.replace('/')
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleKeydown)
})

function handleKeydown(event) {
  if (event.key === 'Escape' && lightboxImage.value) {
    closeLightbox()
  }
}
</script>