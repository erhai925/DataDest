<template>
  <div class="certificate-detail" v-loading="loading">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销毁凭证详情</span>
          <div>
            <el-button @click="$router.back()">返回</el-button>
            <el-button
              v-if="canVerify"
              type="primary"
              @click="verifyCertificate"
            >
              验证凭证
            </el-button>
          </div>
        </div>
      </template>
      <el-descriptions :column="2" border v-if="certificate">
        <el-descriptions-item label="凭证ID">{{ certificate.certificate_id }}</el-descriptions-item>
        <el-descriptions-item label="验证状态">
          <el-tag :type="certificate.is_valid ? 'success' : 'danger'">
            {{ certificate.is_valid ? '有效' : '无效' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作人">{{ certificate.operator_name }}</el-descriptions-item>
        <el-descriptions-item label="销毁时间">{{ certificate.destruction_time }}</el-descriptions-item>
        <el-descriptions-item label="数据类型">{{ certificate.data_type }}</el-descriptions-item>
        <el-descriptions-item label="设备ID">{{ certificate.device_id || '-' }}</el-descriptions-item>
        <el-descriptions-item label="销毁方法">{{ certificate.destruction_method }}</el-descriptions-item>
        <el-descriptions-item label="覆写轮数">{{ certificate.overwrite_rounds || '-' }}</el-descriptions-item>
        <el-descriptions-item label="合规标准">{{ certificate.standard_compliance || '-' }}</el-descriptions-item>
        <el-descriptions-item label="验证结果">
          <el-tag :type="certificate.verification_passed ? 'success' : 'danger'">
            {{ certificate.verification_passed ? '通过' : '失败' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="当前哈希" :span="2">
          <code>{{ certificate.current_hash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="上一哈希" :span="2" v-if="certificate.previous_hash">
          <code>{{ certificate.previous_hash }}</code>
        </el-descriptions-item>
        <el-descriptions-item label="验证报告" :span="2">
          <pre>{{ JSON.stringify(certificate.verification_report, null, 2) }}</pre>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import type { DestructionCertificate } from '@/types'

const route = useRoute()
const authStore = useAuthStore()

const certificate = ref<DestructionCertificate | null>(null)
const loading = ref(false)

const canVerify = computed(() => 
  authStore.user?.role === 'admin' || authStore.user?.role === 'auditor'
)

const loadCertificate = async () => {
  loading.value = true
  try {
    const response = await api.get(`/certificates/${route.params.id}`)
    certificate.value = response.data
  } catch (error) {
    ElMessage.error('加载凭证失败')
  } finally {
    loading.value = false
  }
}

const verifyCertificate = async () => {
  try {
    const response = await api.post(`/certificates/${route.params.id}/verify`, {})
    if (response.data.valid) {
      ElMessage.success('凭证验证通过，未被篡改')
    } else {
      ElMessage.error('凭证验证失败，可能已被篡改')
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '验证失败')
  }
}

onMounted(() => {
  loadCertificate()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

code {
  background-color: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: monospace;
  font-size: 12px;
}

pre {
  background-color: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
  max-height: 400px;
  overflow-y: auto;
}
</style>





