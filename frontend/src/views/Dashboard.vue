<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-value">{{ stats.pending }}</div>
            <div class="stat-label">待审批任务</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-value">{{ stats.completed }}</div>
            <div class="stat-label">已完成任务</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-value">{{ stats.certificates }}</div>
            <div class="stat-label">销毁凭证</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-value">{{ stats.policies }}</div>
            <div class="stat-label">销毁策略</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="recent-tasks" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>最近任务</span>
          <el-button type="primary" @click="$router.push('/tasks/create')">
            创建任务
          </el-button>
        </div>
      </template>
      <el-table :data="recentTasks" style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" />
        <el-table-column prop="data_type" label="数据类型" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" />
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button link type="primary" @click="$router.push(`/tasks/${row.id}`)">
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '@/services/api'
import type { DestructionTask } from '@/types'

const stats = ref({
  pending: 0,
  completed: 0,
  certificates: 0,
  policies: 0
})

const recentTasks = ref<DestructionTask[]>([])

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    in_progress: 'info',
    completed: 'success',
    failed: 'danger',
    cancelled: 'info'
  }
  return map[status] || ''
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    pending: '待审批',
    approved: '已审批',
    rejected: '已拒绝',
    in_progress: '执行中',
    completed: '已完成',
    failed: '失败',
    cancelled: '已取消'
  }
  return map[status] || status
}

onMounted(async () => {
  try {
    // 获取统计数据
    const tasksRes = await api.get('/tasks?limit=100')
    const tasks = tasksRes.data
    stats.value.pending = tasks.filter((t: DestructionTask) => t.status === 'pending').length
    stats.value.completed = tasks.filter((t: DestructionTask) => t.status === 'completed').length
    
    const certsRes = await api.get('/certificates?limit=1000')
    stats.value.certificates = certsRes.data.length
    
    const policiesRes = await api.get('/policies')
    stats.value.policies = policiesRes.data.length
    
    // 获取最近任务
    recentTasks.value = tasks.slice(0, 10)
  } catch (error) {
    console.error('加载数据失败:', error)
  }
})
</script>

<style scoped>
.stat-card {
  text-align: center;
}

.stat-content {
  padding: 20px 0;
}

.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>





