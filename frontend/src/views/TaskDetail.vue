<template>
  <div class="task-detail" v-loading="loading">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>任务详情</span>
          <div>
            <el-button @click="$router.back()">返回</el-button>
            <el-button
              v-if="task?.status === 'approved' && canExecute"
              type="primary"
              @click="executeTask"
            >
              执行任务
            </el-button>
          </div>
        </div>
      </template>
      <el-descriptions :column="2" border v-if="task">
        <el-descriptions-item label="任务名称">{{ task.task_name }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(task.status)">{{ getStatusText(task.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="数据类型">{{ task.data_type }}</el-descriptions-item>
        <el-descriptions-item label="敏感级别">
          <el-tag :type="getSensitivityType(task.data_sensitivity)">
            {{ getSensitivityText(task.data_sensitivity) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="销毁方法">
          <div>
            <el-tag :type="getDestructionMethodType(task.destruction_method)" size="small">
              {{ getDestructionMethodCategory(task.destruction_method, task.data_type) }}
            </el-tag>
            <el-tag :type="getDestructionMethodType(task.destruction_method)" style="margin-left: 5px">
              {{ getDestructionMethodText(task.destruction_method) }}
            </el-tag>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="覆写轮数">{{ task.overwrite_rounds }}</el-descriptions-item>
        <el-descriptions-item label="合规标准">{{ task.standard_compliance || '-' }}</el-descriptions-item>
        <el-descriptions-item label="设备ID">{{ task.device_id || '-' }}</el-descriptions-item>
        <el-descriptions-item label="数据路径">{{ task.data_path || '-' }}</el-descriptions-item>
        <el-descriptions-item label="数据大小">{{ task.data_size ? task.data_size + ' GB' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="部门">{{ task.department || '-' }}</el-descriptions-item>
        <el-descriptions-item label="项目">{{ task.project || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ task.created_at }}</el-descriptions-item>
        <el-descriptions-item label="完成时间">{{ task.completed_at || '-' }}</el-descriptions-item>
        <el-descriptions-item label="验证结果" :span="2">
          <el-tag :type="task.verification_passed ? 'success' : 'danger'">
            {{ task.verification_passed ? '验证通过' : '验证失败' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="任务描述" :span="2">{{ task.description || '-' }}</el-descriptions-item>
        <el-descriptions-item label="执行日志" :span="2" v-if="task.execution_log">
          <pre>{{ task.execution_log }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2" v-if="task.error_message">
          <el-alert type="error" :closable="false">{{ task.error_message }}</el-alert>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import type { DestructionTask } from '@/types'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const task = ref<DestructionTask | null>(null)
const loading = ref(false)

const canExecute = computed(() => 
  authStore.user?.role === 'admin' || authStore.user?.role === 'operator'
)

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

const getSensitivityType = (sensitivity: string) => {
  const map: Record<string, string> = {
    normal: '',
    sensitive: 'warning',
    highly_sensitive: 'danger'
  }
  return map[sensitivity] || ''
}

const getSensitivityText = (sensitivity: string) => {
  const map: Record<string, string> = {
    normal: '普通',
    sensitive: '敏感',
    highly_sensitive: '高密级'
  }
  return map[sensitivity] || sensitivity
}

const getDestructionMethodType = (method: string | undefined) => {
  if (!method) return ''
  // 物理销毁
  if (['degaussing', 'shredding', 'physical_destruction'].includes(method)) {
    return 'danger'
  }
  // 远程销毁
  if (method === 'remote_destruction') {
    return 'warning'
  }
  // 逻辑销毁
  return 'info'
}

const getDestructionMethodText = (method: string | undefined) => {
  if (!method) return '-'
  const map: Record<string, string> = {
    quick_delete: '快速删除',
    single_overwrite: '单次覆写',
    multi_overwrite: '多次覆写',
    dod_5220_22_m: 'DoD 5220.22-M 标准',
    nist_sp_800_88: 'NIST SP 800-88 标准',
    crypto_erase: '加密密钥销毁',
    physical_destruction: '物理销毁',
    degaussing: '消磁',
    shredding: '粉碎',
    remote_destruction: '远程销毁'
  }
  return map[method] || method
}

const getDestructionMethodCategory = (method: string | undefined, dataType: string) => {
  if (!method) {
    // 根据数据类型判断
    if (dataType === 'server' || dataType === 'vm') {
      return '远程销毁'
    }
    return '自动匹配'
  }
  // 物理销毁
  if (['degaussing', 'shredding', 'physical_destruction'].includes(method)) {
    return '物理销毁'
  }
  // 远程销毁
  if (method === 'remote_destruction' || dataType === 'server' || dataType === 'vm') {
    return '远程销毁'
  }
  // 逻辑销毁
  return '逻辑销毁'
}

const loadTask = async () => {
  loading.value = true
  try {
    const response = await api.get(`/tasks/${route.params.id}`)
    task.value = response.data
  } catch (error) {
    ElMessage.error('加载任务失败')
    router.back()
  } finally {
    loading.value = false
  }
}

const executeTask = async () => {
  try {
    await ElMessageBox.confirm('确定要执行此销毁任务吗？此操作不可撤销！', '确认执行', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.post(`/tasks/${route.params.id}/execute`)
    ElMessage.success('任务执行中...')
    loadTask()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '执行失败')
    }
  }
}

onMounted(() => {
  loadTask()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

pre {
  background-color: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>





