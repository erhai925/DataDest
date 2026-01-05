<template>
  <el-config-provider :locale="zhCn">
    <router-view />
  </el-config-provider>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { ElConfigProvider } from 'element-plus'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
import api from '@/services/api'

// 加载favicon（使用公开接口，不需要认证）
const loadFavicon = async () => {
  try {
    // 使用公开接口，不需要token
    const link = document.querySelector("link[rel*='icon']") as HTMLLinkElement || document.createElement('link')
    link.type = 'image/x-icon'
    link.rel = 'shortcut icon'
    link.href = `/api/system/logos/active/favicon`
    document.getElementsByTagName('head')[0].appendChild(link)
  } catch (error) {
    // 忽略错误，使用默认favicon
  }
}

onMounted(() => {
  loadFavicon()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}
</style>





