<template>
  <main class="resources-page">
    <header class="public-nav">
      <div class="brand-link">
        <span class="brand-mark">Py</span>
        <span>资源展示</span>
      </div>
      <div class="topbar-actions">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink v-if="auth.canAccessTeacherDashboard" class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/student/growth">成长档案</RouterLink>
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

      <!-- 入门语法视频：单播放器+选集模式 -->
      <div v-if="selectedCategory === '入门语法视频'" class="video-player-wrapper">
        <div class="video-player-main">
          <div class="video-player-container">
            <iframe
              v-if="selectedVideo"
              :src="`https://player.bilibili.com/player.html?bvid=BV1V64y1h7mZ&p=${selectedVideo}&autoplay=0`"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
              loading="lazy"
            ></iframe>
            <div v-else class="video-placeholder">
              <p>请从右侧选择集数</p>
            </div>
          </div>
          <div class="video-info">
            <h3>{{ currentVideoTitle }}</h3>
          </div>
        </div>
        <div class="video-episode-list">
          <p class="episode-list-title">选集列表 · 共{{ syntaxEpisodes.length }}集</p>
          <div class="episode-list">
            <button
              v-for="ep in syntaxEpisodes"
              :key="ep"
              :class="{ active: selectedVideo === ep }"
              type="button"
              @click="selectVideo(ep)"
            >
              <span class="episode-num">{{ ep.toString().padStart(2, '0') }}</span>
              <span class="episode-title">{{ getEpisodeTitleShort(ep) }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- 代码纠错视频：单播放器+选集模式 -->
      <div v-else-if="selectedCategory === '代码纠错视频'" class="video-player-wrapper">
        <div class="video-player-main">
          <div class="video-player-container">
            <iframe
              v-if="selectedDebugVideo"
              :src="`https://player.bilibili.com/player.html?bvid=BV1VL5azYEcc&p=${selectedDebugVideo}&autoplay=0`"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowfullscreen
              loading="lazy"
            ></iframe>
            <div v-else class="video-placeholder">
              <p>请从右侧选择集数</p>
            </div>
          </div>
          <div class="video-info">
            <h3>{{ currentDebugVideoTitle }}</h3>
          </div>
        </div>
        <div class="video-episode-list">
          <p class="episode-list-title">选集列表 · 共{{ debugEpisodes.length }}集</p>
          <div class="episode-list">
            <button
              v-for="ep in debugEpisodes"
              :key="ep"
              :class="{ active: selectedDebugVideo === ep }"
              type="button"
              @click="selectDebugVideo(ep)"
            >
              <span class="episode-num">{{ ep.toString().padStart(2, '0') }}</span>
              <span class="episode-title">{{ getDebugVideoTitleShort(ep) }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- 其他分类：网格展示 -->
      <div v-else class="resource-grid">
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
            <span class="resource-category-tag">{{ resource.category }}</span>
            <h2 class="resource-card-title">{{ resource.title }}</h2>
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
const selectedVideo = ref(1)
const syntaxEpisodes = Array.from({ length: 37 }, (_, i) => i + 1)
const selectedDebugVideo = ref(1)
const debugEpisodes = Array.from({ length: 23 }, (_, i) => i + 1)

const selectedCategory = computed(() => {
  const category = route.query.category
  return resourceCategories.includes(category) ? category : '全部'
})

const currentVideoTitle = computed(() => {
  return `第${selectedVideo.value}集：${getEpisodeTitle(selectedVideo.value)}`
})

const currentDebugVideoTitle = computed(() => {
  return `第${selectedDebugVideo.value}集：${getDebugVideoTitle(selectedDebugVideo.value)}`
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

function getEpisodeTitle(ep) {
  const titles = {
    1: 'Python入门介绍', 2: 'Python环境搭建', 3: '第一个程序', 4: '变量与数据类型',
    5: '变量命名规则', 6: '运算符', 7: '条件语句if', 8: '嵌套if语句',
    9: '循环语句for', 10: '循环语句while', 11: 'break和continue', 12: '嵌套循环',
    13: '字符串基础', 14: '字符串索引与切片', 15: '字符串方法', 16: '列表基础',
    17: '列表操作', 18: '元组', 19: '字典基础', 20: '字典操作',
    21: '集合', 22: '函数定义', 23: '函数参数', 24: '返回值',
    25: '变量作用域', 26: 'lambda函数', 27: '模块与导入', 28: '文件操作',
    29: '异常处理', 30: '类与对象', 31: '类的继承', 32: '迭代器与生成器',
    33: '装饰器', 34: '常用内置函数', 35: '列表推导式', 36: '集合与字典推导式',
    37: 'Python入门总结'
  }
  return titles[ep] || 'Python入门'
}

function selectVideo(ep) {
  selectedVideo.value = ep
}

function getEpisodeTitleShort(ep) {
  const titles = {
    1: 'Python入门介绍', 2: '环境搭建', 3: '第一个程序', 4: '变量与数据类型',
    5: '变量命名规则', 6: '运算符', 7: '条件语句if', 8: '嵌套if语句',
    9: '循环语句for', 10: '循环语句while', 11: 'break和continue', 12: '嵌套循环',
    13: '字符串基础', 14: '字符串索引与切片', 15: '字符串方法', 16: '列表基础',
    17: '列表操作', 18: '元组', 19: '字典基础', 20: '字典操作',
    21: '集合', 22: '函数定义', 23: '函数参数', 24: '返回值',
    25: '变量作用域', 26: 'lambda函数', 27: '模块与导入', 28: '文件操作',
    29: '异常处理', 30: '类与对象', 31: '类的继承', 32: '迭代器与生成器',
    33: '装饰器', 34: '常用内置函数', 35: '列表推导式', 36: '集合与字典推导式',
    37: 'Python入门总结'
  }
  return titles[ep] || 'Python入门'
}

function getDebugVideoTitle(ep) {
  const titles = {
    1: '常见错误类型', 2: 'SyntaxError解析', 3: 'NameError解决', 4: 'TypeError排查',
    5: 'IndexError修复', 6: 'KeyError处理', 7: 'ValueError分析', 8: 'AttributeError定位',
    9: 'ImportError解决', 10: 'FileNotFoundError', 11: 'ZeroDivisionError', 12: 'IndentationError',
    13: 'TabError详解', 14: 'RecursionError', 15: 'MemoryError处理', 16: 'OverflowError',
    17: 'StopIteration', 18: 'AssertionError', 19: 'UnicodeError', 20: 'LookupError',
    21: '环境配置错误', 22: '版本兼容问题', 23: '代码纠错总结'
  }
  return titles[ep] || '代码纠错'
}

function getDebugVideoTitleShort(ep) {
  const titles = {
    1: '常见错误类型', 2: 'SyntaxError解析', 3: 'NameError解决', 4: 'TypeError排查',
    5: 'IndexError修复', 6: 'KeyError处理', 7: 'ValueError分析', 8: 'AttributeError定位',
    9: 'ImportError解决', 10: 'FileNotFound', 11: 'ZeroDivision', 12: 'Indentation',
    13: 'TabError', 14: 'Recursion', 15: 'MemoryError', 16: 'OverflowError',
    17: 'StopIteration', 18: 'AssertionError', 19: 'UnicodeError', 20: 'LookupError',
    21: '环境配置', 22: '版本兼容', 23: '纠错总结'
  }
  return titles[ep] || '代码纠错'
}

function selectDebugVideo(ep) {
  selectedDebugVideo.value = ep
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
