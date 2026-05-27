import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { noAuth: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '态势感知大屏' } },
      { path: 'alerts', name: 'Alerts', component: () => import('../views/Alerts.vue'), meta: { title: '告警与研判' } },
      { path: 'intelligence', name: 'Intelligence', component: () => import('../views/Intelligence.vue'), meta: { title: '情报采集管理', adminOnly: true } },
      { path: 'attack', name: 'Attack', component: () => import('../views/Attack.vue'), meta: { title: 'ATT&CK 矩阵' } },
      { path: 'stix', name: 'Stix', component: () => import('../views/Stix.vue'), meta: { title: 'STIX 管理' } },
      { path: 'reports', name: 'Reports', component: () => import('../views/Reports.vue'), meta: { title: '安全审计报表' } },
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (!to.meta.noAuth && !token) {
    next('/login')
    return
  }
  // adminOnly routes - redirect non-admin to dashboard
  if (to.meta.adminOnly) {
    const role = localStorage.getItem('role')
    if (role !== 'admin') {
      alert('当前账号无权限访问该页面')
      next('/dashboard')
      return
    }
  }
  next()
})

export default router
