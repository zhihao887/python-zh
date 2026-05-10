import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './styles.css'

window.__VIBECODING_BUILD__ = '2026-05-08-utf8-1'

createApp(App)
  .use(createPinia())
  .use(router)
  .mount('#app')
