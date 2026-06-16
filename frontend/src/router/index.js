import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'communities', component: () => import('../views/Communities.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'houses', component: () => import('../views/Houses.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'bills', component: () => import('../views/Bills.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'repairs', component: () => import('../views/Repairs.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'announcements', component: () => import('../views/Announcements.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'visitors', component: () => import('../views/Visitors.vue'), meta: { role: ['admin', 'manager', 'staff'] } },
      { path: 'users', component: () => import('../views/Users.vue'), meta: { role: ['admin'] } },
    ]
  },
  {
    path: '/owner',
    component: () => import('../views/OwnerLayout.vue'),
    redirect: '/owner/dashboard',
    meta: { role: ['owner'] },
    children: [
      { path: 'dashboard', component: () => import('../views/owner/OwnerDashboard.vue') },
      { path: 'houses', component: () => import('../views/owner/OwnerHouses.vue') },
      { path: 'bills', component: () => import('../views/owner/OwnerBills.vue') },
      { path: 'repairs', component: () => import('../views/owner/OwnerRepairs.vue') },
      { path: 'visitors', component: () => import('../views/owner/OwnerVisitors.vue') },
      { path: 'announcements', component: () => import('../views/owner/OwnerAnnouncements.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (!to.meta.public && !store.isLoggedIn) {
    return '/login'
  }
  if (to.meta.role && store.userInfo && !to.meta.role.includes(store.userInfo.role)) {
    if (store.userInfo.role === 'owner') {
      return '/owner/dashboard'
    } else {
      return '/dashboard'
    }
  }
})

export default router
