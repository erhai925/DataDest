<template>
  <div class="tasks-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销毁任务列表</span>
          <el-button type="primary" @click="$router.push('/tasks/create')">
            创建任务
          </el-button>
        </div>
      </template>
      <el-table :data="tasks" v-loading="loading" style="width: 100%">
        <el-table-column prop="task_name" label="任务名称" width="200" />
        <el-table-column prop="data_type" label="数据类型" width="120" />
        <el-table-column prop="data_sensitivity" label="敏感级别" width="120">
          <template #default="{ row }">
            <el-tag :type="getSensitivityType(row.data_sensitivity)">
              {{ getSensitivityText(row.data_sensitivity) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="destruction_method" label="销毁方法" width="200">
          <template #default="{ row }">
            <div>
              <el-tag :type="getDestructionMethodType(row.destruction_method)" size="small">
                {{ getDestructionMethodCategory(row.destruction_method, row.data_type) }}
              </el-tag>
              <el-tag :type="getDestructionMethodType(row.destruction_method)" style="margin-left: 5px">
                {{ getDestructionMethodText(row.destruction_method) }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="viewTask(row.id)">查看</el-button>
            <el-button
              v-if="row.status === 'pending' && canApprove"
              link
              type="success"
              @click="approveTask(row.id, true)"
            >
              批准
            </el-button>
            <el-button
              v-if="row.status === 'pending' && canApprove"
              link
              type="danger"
              @click="approveTask(row.id, false)"
            >
              拒绝
            </el-button>
            <el-button
              v-if="row.status === 'approved' && canExecute"
              link
              type="primary"
              @click="executeTask(row.id)"
            >
              执行
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import type { DestructionTask } from '@/types'

const router = useRouter()
const authStore = useAuthStore()

const tasks = ref<DestructionTask[]>([])
const loading = ref(false)

const canApprove = computed(() => 
  authStore.user?.role === 'admin' || authStore.user?.role === 'approver'
)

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
    dod_5220_22_m: 'DoD 5220.22-M',
    nist_sp_800_88: 'NIST SP 800-88',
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

const loadTasks = async () => {
  loading.value = true
  try {
    const response = await api.get('/tasks')
    tasks.value = response.data
  } catch (error) {
    ElMessage.error('加载任务失败')
  } finally {
    loading.value = false
  }
}

const viewTask = (id: number) => {
  router.push(`/tasks/${id}`)
}

const approveTask = async (id: number, approved: boolean) => {
  try {
    const { value } = await ElMessageBox.prompt(
      '请输入审批意见',
      approved ? '批准任务' : '拒绝任务',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputType: 'textarea'
      }
    )
    
    await api.post(`/tasks/${id}/approve`, {
      approved,
      comment: value
    })
    
    ElMessage.success(approved ? '任务已批准' : '任务已拒绝')
    loadTasks()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

const executeTask = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要执行此销毁任务吗？此操作不可撤销！', '确认执行', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.post(`/tasks/${id}/execute`)
    ElMessage.success('任务执行中...')
    loadTasks()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '执行失败')
    }
  }
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>





