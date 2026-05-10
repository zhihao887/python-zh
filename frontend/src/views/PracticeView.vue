<template>
  <main class="practice-page">
    <header class="practice-topbar">
      <div>
        <p class="eyebrow">练习空间</p>
        <h1>在线运行 Python 代码</h1>
        <p class="practice-subtitle">先写代码并观察输出，再回学习空间继续提问或纠错。</p>
      </div>
      <div class="practice-actions">
        <RouterLink class="ghost-button" to="/">返回首页</RouterLink>
        <RouterLink class="ghost-button" to="/chat">返回学习空间</RouterLink>
        <RouterLink class="ghost-button" to="/resources">查看资源</RouterLink>
        <a class="primary-button" :href="practiceUrl" target="_blank" rel="noreferrer">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M14 5h5v5M10 14 19 5M19 14v5h-5M5 10l9-9" />
          </svg>
          新窗口打开
        </a>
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
const practiceUrl = 'https://www.jyshare.com/compile/9/'
</script>
