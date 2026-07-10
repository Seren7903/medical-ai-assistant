import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '@/views/Dashboard.vue'
import Patients from '@/views/Patients.vue'
import PatientDetail from '@/views/PatientDetail.vue'
import CaseForm from '@/views/CaseForm.vue'
import DiagnosisAssistant from '@/views/DiagnosisAssistant.vue'
import Settings from '@/views/Settings.vue'
import Login from '@/views/Login.vue'

const routes = [
  { path: '/login', name: 'Login', component: Login, meta: { public: true } },
  { path: '/', name: 'Dashboard', component: Dashboard },
  { path: '/patients', name: 'Patients', component: Patients },
  { path: '/patients/:id', name: 'PatientDetail', component: PatientDetail },
  { path: '/patients/:patientId/cases/new', name: 'NewCase', component: CaseForm },
  { path: '/cases/:id/edit', name: 'EditCase', component: CaseForm },
  { path: '/diagnosis', name: 'DiagnosisAssistant', component: DiagnosisAssistant },
  { path: '/settings', name: 'Settings', component: Settings },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  if (!to.meta.public && !token) {
    next({ name: 'Login' })
  } else if (to.meta.public && token) {
    next({ name: 'Dashboard' })
  } else {
    next()
  }
})

export default router
