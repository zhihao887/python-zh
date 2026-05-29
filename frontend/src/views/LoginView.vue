<template>
  <main class="auth-page">
    <section class="auth-hero">
      <p class="eyebrow">🌟 面向 Python 初学者</p>
      <h1>从看懂报错开始，建立自己的编程学习节奏。</h1>
      <p class="auth-hero-subtitle">
        🎯 结合智能问答、代码纠错、学习画像和练习空间，让初学者能更快定位问题、理解原因并持续练习。
      </p>

      <div class="auth-stats">
        <div class="auth-stat-item">
          <span class="stat-icon">🎓</span>
          <span class="stat-number">50+</span>
          <span class="stat-label">学习关卡</span>
        </div>
        <div class="stat-divider"></div>
        <div class="auth-stat-item">
          <span class="stat-icon">🏆</span>
          <span class="stat-number">20+</span>
          <span class="stat-label">徽章成就</span>
        </div>
        <div class="stat-divider"></div>
        <div class="auth-stat-item">
          <span class="stat-icon">💬</span>
          <span class="stat-number">AI</span>
          <span class="stat-label">智能辅导</span>
        </div>
      </div>
    </section>

    <section class="auth-panel">
      <div class="auth-tabs" role="tablist" aria-label="账号操作">
        <button :class="{ active: mode === 'login' }" type="button" @click="mode = 'login'">登录</button>
        <button :class="{ active: mode === 'register' }" type="button" @click="mode = 'register'">注册</button>
      </div>

      <form class="auth-form" @submit.prevent="submit">
        <label>
          <span>✨ 用户名</span>
          <input v-model.trim="form.username" autocomplete="username" required />
        </label>

        <label v-if="mode === 'register'">
          <span>📧 邮箱</span>
          <input v-model.trim="form.email" type="email" autocomplete="email" required />
        </label>

        <label>
          <span>🔐 密码</span>
          <input v-model="form.password" type="password" autocomplete="current-password" required minlength="6" />
        </label>

        <p v-if="error" class="form-error">{{ error }}</p>

        <button class="primary-button auth-submit-btn" type="submit" :disabled="submitting">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M5 12h14M13 6l6 6-6 6" />
          </svg>
          {{ submitting ? '处理中...' : mode === 'login' ? '🚀 进入学习空间' : '🌈 创建学生账号' }}
        </button>
      </form>
    </section>
  </main>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const mode = ref('login')
const submitting = ref(false)
const error = ref('')
const form = reactive({
  username: '',
  email: '',
  password: ''
})

async function submit() {
  submitting.value = true
  error.value = ''
  try {
    if (mode.value === 'login') {
      await auth.login({ username: form.username, password: form.password })
    } else {
      await auth.register({ username: form.username, email: form.email, password: form.password })
    }
    router.replace(resolveRedirect())
  } catch (err) {
    error.value = err.message || '操作失败'
  } finally {
    submitting.value = false
  }
}

function resolveRedirect() {
  const redirect = route.query.redirect
  if (typeof redirect === 'string' && redirect.startsWith('/')) {
    return redirect
  }
    if (auth.isAdmin) {
      return '/admin/learning'
    }
    return auth.isTeacher ? '/teacher/dashboard' : '/student/dashboard'
}
</script>
