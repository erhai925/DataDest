<template>
  <div class="certificates-page">
    <el-card>
      <template #header>
        <span>销毁凭证列表</span>
      </template>
      <el-table :data="certificates" v-loading="loading" style="width: 100%">
        <el-table-column prop="certificate_id" label="凭证ID" width="200" />
        <el-table-column prop="operator_name" label="操作人" width="120" />
        <el-table-column prop="data_type" label="数据类型" width="120" />
        <el-table-column prop="destruction_method" label="销毁方法" width="150" />
        <el-table-column prop="verification_passed" label="验证结果" width="120">
          <template #default="{ row }">
            <el-tag :type="row.verification_passed ? 'success' : 'danger'">
              {{ row.verification_passed ? '通过' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="destruction_time" label="销毁时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button link type="primary" @click="viewCertificate(row.certificate_id)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/services/api'
import type { DestructionCertificate } from '@/types'

const router = useRouter()
const certificates = ref<DestructionCertificate[]>([])
const loading = ref(false)

const loadCertificates = async () => {
  loading.value = true
  try {
    const response = await api.get('/certificates')
    certificates.value = response.data
  } catch (error) {
    ElMessage.error('加载凭证失败')
  } finally {
    loading.value = false
  }
}

const viewCertificate = (id: string) => {
  router.push(`/certificates/${id}`)
}

onMounted(() => {
  loadCertificates()
})
</script>





