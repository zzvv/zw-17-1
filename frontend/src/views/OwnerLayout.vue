<template>
  <el-container class="layout">
    <el-aside width="210px" class="aside">
      <div class="logo">
        <el-icon :size="22"><House /></el-icon>
        <span>业主自助服务</span>
      </div>
      <el-menu :default-active="route.path" router class="menu" background-color="#1a2a3a" text-color="#b0b0c0" active-text-color="#67c23a">
        <el-menu-item index="/owner/dashboard"><el-icon><Odometer /></el-icon><span>我的首页</span></el-menu-item>
        <el-menu-item index="/owner/houses"><el-icon><HomeFilled /></el-icon><span>我的房屋</span></el-menu-item>
        <el-menu-item index="/owner/bills"><el-icon><Money /></el-icon><span>我的账单</span></el-menu-item>
        <el-menu-item index="/owner/repairs"><el-icon><Tools /></el-icon><span>报修工单</span></el-menu-item>
        <el-menu-item index="/owner/visitors"><el-icon><User /></el-icon><span>访客审批</span></el-menu-item>
        <el-menu-item index="/owner/announcements"><el-icon><Bell /></el-icon><span>小区公告</span></el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="header-title">{{ pageTitle }}</span>
        <div class="header-right">
          <el-tag v-if="userStore.userInfo" size="small" type="success" effect="plain">{{ userStore.userInfo.real_name || userStore.userInfo.username }}</el-tag>
          <el-tag size="small" effect="plain">业主</el-tag>
          <el-button size="small" @click="logout" text><el-icon><SwitchButton /></el-icon> 退出</el-button>
        </div>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'
import { House, Odometer, HomeFilled, Money, Tools, User, Bell, SwitchButton } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const pageTitle = computed(() => {
  const map = {
    '/owner/dashboard': '我的首页',
    '/owner/houses': '我的房屋',
    '/owner/bills': '我的账单',
    '/owner/repairs': '报修工单',
    '/owner/visitors': '访客审批',
    '/owner/announcements': '小区公告',
  }
  return map[route.path] || '业主服务'
})

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout { height: 100vh; background: #f5f7fa; }
.aside { background: #1a2a3a; }
.logo { height: 56px; display: flex; align-items: center; gap: 10px; padding: 0 18px; color: #fff; font-size: 16px; font-weight: 600; border-bottom: 1px solid #2d4a5e; }
.menu { border-right: none; }
.header { display: flex; align-items: center; justify-content: space-between; background: #fff; border-bottom: 1px solid #e4e7ed; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.header-title { font-size: 16px; font-weight: 600; color: #333; }
.header-right { display: flex; align-items: center; gap: 12px; }
.main { padding: 20px; overflow: auto; }
</style>
