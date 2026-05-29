import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import MainHome from '../views/MainHome.vue'
import LoginView from '../views/LoginView.vue'
import StudentHome from '../views/StudentHome.vue'
import AdminUsers from '../views/AdminUsers.vue'
import AdminLearningView from '../views/AdminLearningView.vue'
import LearnView from '../views/LearnView.vue'
import PracticeView from '../views/PracticeView.vue'
import ResourcesView from '../views/ResourcesView.vue'
import TeacherDashboard from '../views/TeacherDashboard.vue'
import StudentDashboard from '../views/StudentDashboard.vue'
import StudentGrowth from '../views/StudentGrowth.vue'
import StudentMistakes from '../views/StudentMistakes.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'main-home', component: MainHome },
    { path: '/student/dashboard', name: 'student-dashboard', component: StudentDashboard, meta: { requiresAuth: true } },
    { path: '/student/growth', name: 'student-growth', component: StudentGrowth, meta: { requiresAuth: true } },
    { path: '/student/mistakes', name: 'student-mistakes', component: StudentMistakes, meta: { requiresAuth: true } },
    { path: '/learn', name: 'learn', component: LearnView, meta: { requiresAuth: true } },
    { path: '/practice', name: 'practice', component: PracticeView, meta: { requiresAuth: true } },
    { path: '/chat', name: 'student-home', component: StudentHome, meta: { requiresAuth: true } },
    { path: '/resources', name: 'resources', component: ResourcesView, meta: { requiresAuth: true } },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/teacher/dashboard', name: 'teacher-dashboard', component: TeacherDashboard, meta: { requiresAuth: true, requiresTeacher: true } },
    { path: '/admin/users', name: 'admin-users', component: AdminUsers, meta: { requiresAuth: true, requiresAdmin: true } },
    { path: '/admin/learning', name: 'admin-learning', component: AdminLearningView, meta: { requiresAuth: true, requiresAdmin: true } }
  ]
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  await auth.bootstrap()

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: 'learn' }
  }

  if (to.meta.requiresTeacher && !auth.canAccessTeacherDashboard) {
    return { name: 'learn' }
  }

  if (to.name === 'login' && auth.isAuthenticated) {
    const redirect = typeof to.query.redirect === 'string' && to.query.redirect.startsWith('/')
      ? to.query.redirect
      : null
    if (redirect) {
      return redirect
    }
    if (auth.isAdmin) {
      return { name: 'admin-learning' }
    }
    return auth.isTeacher ? { name: 'teacher-dashboard' } : { name: 'student-dashboard' }
  }
})

export default router
