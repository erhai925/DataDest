<template>
  <div class="audit-page">
    <el-card>
      <template #header>
        <span>审计日志</span>
      </template>
      <el-table :data="logs" v-loading="loading" style="width: 100%">
        <el-table-column prop="created_at" label="时间" width="180" />
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作" width="150">
          <template #default="{ row }">
            {{ getActionText(row.action) }}
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" label="资源类型" width="120" />
        <el-table-column prop="resource_id" label="资源ID" width="100" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="ip_address" label="IP地址" width="130" />
      </el-table>
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadLogs"
        style="margin-top: 20px"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/services/api'
import type { AuditLog } from '@/types'

const logs = ref<AuditLog[]>([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const getActionText = (action: string) => {
  const map: Record<string, string> = {
    create_task: '创建任务',
    approve_task: '批准任务',
    reject_task: '拒绝任务',
    execute_task: '执行任务',
    cancel_task: '取消任务',
    view_certificate: '查看凭证',
    create_policy: '创建策略',
    update_policy: '更新策略',
    delete_policy: '删除策略',
    login: '登录',
    logout: '登出'
  }
  return map[action] || action
}

const loadLogs = async () => {
  loading.value = true
  try {
    const response = await api.get('/audit', {
      params: {
        page: page.value,
        page_size: pageSize.value
      }
    })
    logs.value = response.data
    total.value = response.data.length
  } catch (error) {
    ElMessage.error('加载日志失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadLogs()
})
</script>





