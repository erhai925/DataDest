<template>
  <div class="policies-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销毁策略列表</span>
          <el-button type="primary" @click="showCreateDialog = true">创建策略</el-button>
        </div>
      </template>
      <el-table :data="policies" v-loading="loading" style="width: 100%">
        <el-table-column prop="policy_name" label="策略名称" />
        <el-table-column prop="data_sensitivity" label="敏感级别" width="120">
          <template #default="{ row }">
            {{ row.data_sensitivity || '全部' }}
          </template>
        </el-table-column>
        <el-table-column prop="destruction_method" label="销毁方法" />
        <el-table-column prop="overwrite_rounds" label="覆写轮数" width="100" />
        <el-table-column prop="standard_compliance" label="合规标准" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'">
              {{ row.status === 'active' ? '激活' : '未激活' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button link type="primary" @click="editPolicy(row)">编辑</el-button>
            <el-button link type="danger" @click="deletePolicy(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建/编辑策略对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingPolicy ? '编辑策略' : '创建策略'"
      width="600px"
    >
      <el-form :model="policyForm" label-width="120px">
        <el-form-item label="策略名称">
          <el-input v-model="policyForm.policy_name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="policyForm.description" type="textarea" />
        </el-form-item>
        <el-form-item label="敏感级别">
          <el-select v-model="policyForm.data_sensitivity" placeholder="全部" clearable>
            <el-option label="普通" value="normal" />
            <el-option label="敏感" value="sensitive" />
            <el-option label="高密级" value="highly_sensitive" />
          </el-select>
        </el-form-item>
        <el-form-item label="销毁方法">
          <el-select v-model="policyForm.destruction_method" style="width: 100%">
            <el-option-group label="物理销毁工具">
              <el-option label="消磁 (Degaussing)" value="degaussing" />
              <el-option label="粉碎 (Shredding)" value="shredding" />
              <el-option label="物理销毁 (Physical Destruction)" value="physical_destruction" />
            </el-option-group>
            <el-option-group label="逻辑销毁工具">
              <el-option label="快速删除 (Quick Delete)" value="quick_delete" />
              <el-option label="单次覆写 (Single Overwrite)" value="single_overwrite" />
              <el-option label="多次覆写 (Multi Overwrite)" value="multi_overwrite" />
              <el-option label="DoD 5220.22-M 标准" value="dod_5220_22_m" />
              <el-option label="NIST SP 800-88 标准" value="nist_sp_800_88" />
              <el-option label="加密密钥销毁 (Crypto Erase)" value="crypto_erase" />
            </el-option-group>
            <el-option-group label="远程销毁服务">
              <el-option label="远程销毁 (Remote Destruction)" value="remote_destruction" />
            </el-option-group>
          </el-select>
        </el-form-item>
        <el-form-item label="覆写轮数">
          <el-input-number v-model="policyForm.overwrite_rounds" :min="1" />
        </el-form-item>
        <el-form-item label="合规标准">
          <el-input v-model="policyForm.standard_compliance" />
        </el-form-item>
        <el-form-item label="优先级">
          <el-input-number v-model="policyForm.priority" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="savePolicy">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'
import type { DestructionPolicy } from '@/types'

const policies = ref<DestructionPolicy[]>([])
const loading = ref(false)
const showCreateDialog = ref(false)
const editingPolicy = ref<DestructionPolicy | null>(null)

const policyForm = ref({
  policy_name: '',
  description: '',
  data_sensitivity: '',
  destruction_method: 'multi_overwrite',
  overwrite_rounds: 3,
  standard_compliance: '',
  priority: 0
})

const loadPolicies = async () => {
  loading.value = true
  try {
    const response = await api.get('/policies')
    policies.value = response.data
  } catch (error) {
    ElMessage.error('加载策略失败')
  } finally {
    loading.value = false
  }
}

const editPolicy = (policy: DestructionPolicy) => {
  editingPolicy.value = policy
  policyForm.value = {
    policy_name: policy.policy_name,
    description: policy.description || '',
    data_sensitivity: policy.data_sensitivity || '',
    destruction_method: policy.destruction_method,
    overwrite_rounds: policy.overwrite_rounds,
    standard_compliance: policy.standard_compliance || '',
    priority: policy.priority
  }
  showCreateDialog.value = true
}

const savePolicy = async () => {
  try {
    if (editingPolicy.value) {
      await api.put(`/policies/${editingPolicy.value.id}`, policyForm.value)
      ElMessage.success('策略更新成功')
    } else {
      await api.post('/policies', policyForm.value)
      ElMessage.success('策略创建成功')
    }
    showCreateDialog.value = false
    editingPolicy.value = null
    policyForm.value = {
      policy_name: '',
      description: '',
      data_sensitivity: '',
      destruction_method: 'multi_overwrite',
      overwrite_rounds: 3,
      standard_compliance: '',
      priority: 0
    }
    loadPolicies()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const deletePolicy = async (id: number) => {
  try {
    await ElMessageBox.confirm('确定要删除此策略吗？', '确认删除', {
      type: 'warning'
    })
    await api.delete(`/policies/${id}`)
    ElMessage.success('策略删除成功')
    loadPolicies()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

onMounted(() => {
  loadPolicies()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>





