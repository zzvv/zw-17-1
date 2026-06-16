import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')
  const isOwner = computed(() => userInfo.value?.role === 'owner')
  const isManager = computed(() => userInfo.value?.role === 'manager')
  const isStaff = computed(() => userInfo.value?.role === 'staff')
  const isManagement = computed(() => ['admin', 'manager', 'staff'].includes(userInfo.value?.role))

  function setToken(t) {
    token.value = t
    localStorage.setItem('token', t)
  }

  function setUser(u) {
    userInfo.value = u
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  return { token, userInfo, isLoggedIn, isAdmin, isOwner, isManager, isStaff, isManagement, setToken, setUser, logout }
})
