<template>
  <el-container class="layout-container">
    <el-aside width="200px" class="sidebar">
      <div class="logo">
        <img 
          v-if="headerLogoUrl" 
          :src="headerLogoUrl" 
          alt="Logo" 
          class="logo-image"
          @error="handleLogoError"
        />
        <h2>数据销毁系统</h2>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        class="sidebar-menu"
      >
        <el-menu-item index="/dashboard">
          <el-icon><House /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/tasks">
          <el-icon><Document /></el-icon>
          <span>销毁任务</span>
        </el-menu-item>
        <el-menu-item index="/certificates">
          <el-icon><Ticket /></el-icon>
          <span>销毁凭证</span>
        </el-menu-item>
        <el-menu-item index="/policies" v-if="isAdmin">
          <el-icon><Setting /></el-icon>
          <span>销毁策略</span>
        </el-menu-item>
        <el-menu-item index="/verification" v-if="isAdmin || isAuditor">
          <el-icon><Search /></el-icon>
          <span>销毁验证</span>
        </el-menu-item>
        <el-menu-item index="/audit" v-if="isAdmin || isAuditor">
          <el-icon><DocumentCopy /></el-icon>
          <span>审计日志</span>
        </el-menu-item>
        <el-menu-item index="/users" v-if="isAdmin">
          <el-icon><UserFilled /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/system-config" v-if="isAdmin">
          <el-icon><Tools /></el-icon>
          <span>系统配置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><User /></el-icon>
              {{ authStore.user?.full_name || authStore.user?.username }}
              <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
  House, Document, Ticket, Setting, DocumentCopy, User, ArrowDown,
  UserFilled, Search, Tools
} from '@element-plus/icons-vue'
import api from '@/services/api'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const activeMenu = computed(() => route.path)
const headerLogoUrl = ref<string>('')

const isAdmin = computed(() => authStore.user?.role === 'admin')
const isAuditor = computed(() => authStore.user?.role === 'auditor')

const loadHeaderLogo = async () => {
  try {
    // 使用公开接口，不需要token
    // 添加时间戳避免浏览器缓存
    const timestamp = new Date().getTime()
    headerLogoUrl.value = `/api/system/logos/active/header?t=${timestamp}`
  } catch (error) {
    // 忽略错误，使用默认文本
  }
}

// 监听logo更新事件
const handleLogoUpdate = () => {
  loadHeaderLogo()
}

// 处理logo加载错误
const handleLogoError = () => {
  // 如果logo加载失败，清空URL显示默认文本
  headerLogoUrl.value = ''
}

const handleCommand = async (command: string) => {
  if (command === 'logout') {
    await authStore.logout()
    router.push('/login')
  }
}

onMounted(async () => {
  // 如果已登录但没有用户信息，重新获取
  if (authStore.isAuthenticated && !authStore.user) {
    try {
      await authStore.fetchCurrentUser()
    } catch (error) {
      // 如果获取失败，可能token已过期，跳转到登录页
      console.error('获取用户信息失败:', error)
    }
  }
  loadHeaderLogo()
  // 监听logo更新事件
  window.addEventListener('logo-updated', handleLogoUpdate)
})

onUnmounted(() => {
  // 清理事件监听
  window.removeEventListener('logo-updated', handleLogoUpdate)
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
  color: #fff;
}

.logo {
  min-height: 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-color: #2b3a4a;
  padding: 10px;
}

.logo-image {
  max-height: 40px;
  max-width: 100%;
  object-fit: contain;
  margin-bottom: 5px;
}

.logo h2 {
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  margin: 0;
  line-height: 1.2;
}

.sidebar-menu {
  border-right: none;
  background-color: #304156;
}

.sidebar-menu .el-menu-item {
  color: #bfcbd9;
}

.sidebar-menu .el-menu-item:hover {
  background-color: #263445;
}

.sidebar-menu .el-menu-item.is-active {
  background-color: #1890ff;
  color: #fff;
}

.header {
  background-color: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 20px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  color: #606266;
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
}
</style>





