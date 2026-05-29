<template>
  <main class="practice-page">
    <header class="public-nav">
      <div class="brand-link">
        <span class="brand-mark">Py</span>
        <span>练习空间</span>
      </div>
      <div class="practice-actions">
        <RouterLink class="ghost-button" to="/student/dashboard">学习首页</RouterLink>
        <RouterLink v-if="auth.canAccessTeacherDashboard" class="ghost-button" to="/teacher/dashboard">教师端</RouterLink>
        <RouterLink class="ghost-button" to="/student/mistakes">错题本</RouterLink>
        <RouterLink class="ghost-button" to="/resources">资源展示</RouterLink>
        <RouterLink class="ghost-button" to="/learn">闯关学习</RouterLink>
        <RouterLink class="ghost-button" to="/chat">自由问答</RouterLink>
        <a class="primary-button" :href="practiceUrl" target="_blank" rel="noreferrer">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M14 5h5v5M10 14 19 5M19 14v5h-5M5 10l9-9" />
          </svg>
          新窗口打开
        </a>
        <button class="ghost-button" type="button" @click="logout">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5M21 12H9" />
          </svg>
          退出
        </button>
      </div>
    </header>

    <section class="practice-layout">
      <aside class="practice-note">
        <h2>使用建议</h2>
        <ul class="practice-note-list">
          <li>适合快速验证 Python 语法、逻辑和输出结果。</li>
          <li>如果运行出错，可以复制代码和报错信息回到“代码纠错”。</li>
          <li>练完后返回学习空间继续提问，会更容易获得针对性帮助。</li>
        </ul>
      </aside>

      <section class="practice-shell" aria-label="Python 在线练习">
        <div class="practice-shell-header">
          <span class="practice-shell-dot"></span>
          <span class="practice-shell-dot"></span>
          <span class="practice-shell-dot"></span>
          <strong>Python 在线练习</strong>
        </div>
        <iframe
          class="practice-frame"
          :src="practiceUrl"
          title="Python 在线练习"
          loading="lazy"
          referrerpolicy="no-referrer"
        ></iframe>
      </section>
    </section>
  </main>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const practiceUrl = 'https://www.jyshare.com/compile/9/'

function logout() {
  auth.logout()
  router.replace('/login')
}
</script>
