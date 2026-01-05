<template>
  <div class="verification-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>销毁验证</span>
          <el-button type="primary" @click="handleVerify">
            <el-icon><Search /></el-icon>
            执行验证
          </el-button>
        </div>
      </template>

      <!-- 验证表单 -->
      <el-form :model="verifyForm" label-width="120px" style="margin-bottom: 20px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="任务ID">
              <el-input-number
                v-model="verifyForm.task_id"
                :min="1"
                placeholder="可选"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="设备路径">
              <el-input v-model="verifyForm.device_path" placeholder="如: /dev/sda" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="文件路径">
              <el-input v-model="verifyForm.file_path" placeholder="如: /path/to/file" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="验证工具">
          <el-checkbox-group v-model="verifyForm.tools">
            <el-checkbox
              v-for="tool in availableTools"
              :key="tool.name"
              :label="tool.name"
              :disabled="!tool.available"
            >
              {{ tool.name }}
              <el-tag v-if="!tool.available" size="small" type="warning" style="margin-left: 5px">
                未安装
              </el-tag>
            </el-checkbox>
          </el-checkbox-group>
        </el-form-item>
      </el-form>

      <!-- 验证报告 -->
      <el-card v-if="report" class="report-card">
        <template #header>
          <div class="card-header">
            <span>验证报告</span>
            <el-tag :type="report.verification_passed ? 'success' : 'danger'" size="large">
              {{ report.verification_passed ? '验证通过' : '验证失败' }}
            </el-tag>
          </div>
        </template>

        <el-descriptions :column="2" border>
          <el-descriptions-item label="验证目标">
            {{ report.target }}
          </el-descriptions-item>
          <el-descriptions-item label="目标类型">
            {{ report.target_type === 'device' ? '设备' : '文件' }}
          </el-descriptions-item>
          <el-descriptions-item label="使用工具数">
            {{ report.tools_count }}
          </el-descriptions-item>
          <el-descriptions-item label="可恢复文件数">
            {{ report.recovered_files_count }}
          </el-descriptions-item>
          <el-descriptions-item label="可恢复数据大小">
            {{ formatFileSize(report.recovered_data_size) }}
          </el-descriptions-item>
          <el-descriptions-item label="验证时间">
            {{ report.verification_time }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider />

        <div class="summary-section">
          <h3>验证总结</h3>
          <p>{{ report.summary }}</p>
        </div>

        <div class="recommendation-section">
          <h3>建议</h3>
          <p>{{ report.recommendation }}</p>
        </div>

        <!-- 详细结果 -->
        <el-divider />
        <div class="detailed-results">
          <h3>详细结果</h3>
          <el-collapse>
            <el-collapse-item
              v-for="(result, toolName) in report.detailed_results"
              :key="toolName"
              :title="toolName"
            >
              <el-descriptions :column="1" border>
                <el-descriptions-item label="工具可用">
                  <el-tag :type="result.available ? 'success' : 'danger'">
                    {{ result.available ? '是' : '否' }}
                  </el-tag>
                </el-descriptions-item>
                <el-descriptions-item label="检测到的文件数">
                  {{ result.recovered_files?.length || 0 }}
                </el-descriptions-item>
                <el-descriptions-item label="数据大小">
                  {{ formatFileSize(result.data_size) }}
                </el-descriptions-item>
                <el-descriptions-item label="错误信息" v-if="result.error">
                  {{ result.error }}
                </el-descriptions-item>
                <el-descriptions-item label="可恢复文件" v-if="result.recovered_files?.length">
                  <el-tag
                    v-for="(file, index) in result.recovered_files.slice(0, 10)"
                    :key="index"
                    style="margin-right: 5px; margin-bottom: 5px"
                  >
                    {{ file }}
                  </el-tag>
                  <span v-if="result.recovered_files.length > 10">
                    等 {{ result.recovered_files.length }} 个文件
                  </span>
                </el-descriptions-item>
              </el-descriptions>
            </el-collapse-item>
          </el-collapse>
        </div>
      </el-card>

      <!-- 可用工具列表 -->
      <el-card v-if="toolsInfo" style="margin-top: 20px">
        <template #header>
          <span>可用验证工具</span>
        </template>
        <el-table :data="availableTools" style="width: 100%">
          <el-table-column prop="name" label="工具名称" />
          <el-table-column prop="command" label="命令" />
          <el-table-column label="状态">
            <template #default="{ row }">
              <el-tag :type="row.available ? 'success' : 'danger'">
                {{ row.available ? '已安装' : '未安装' }}
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import api from '@/services/api'
import type { VerificationReport, VerificationTool } from '@/types'

const verifyForm = ref({
  task_id: null as number | null,
  device_path: '',
  file_path: '',
  tools: [] as string[]
})

const report = ref<VerificationReport | null>(null)
const toolsInfo = ref<{ tools: Record<string, VerificationTool> } | null>(null)
const availableTools = ref<Array<{ name: string; available: boolean; command: string }>>([])

const formatFileSize = (size: number) => {
  if (!size) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  let unitIndex = 0
  let fileSize = size
  while (fileSize >= 1024 && unitIndex < units.length - 1) {
    fileSize /= 1024
    unitIndex++
  }
  return `${fileSize.toFixed(2)} ${units[unitIndex]}`
}

const loadTools = async () => {
  try {
    const response = await api.get('/verification/tools')
    toolsInfo.value = response.data
    availableTools.value = Object.entries(response.data.tools).map(([name, tool]) => ({
      name,
      available: tool.available,
      command: tool.command
    }))
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '加载工具列表失败')
  }
}

const handleVerify = async () => {
  if (!verifyForm.value.task_id && !verifyForm.value.device_path && !verifyForm.value.file_path) {
    ElMessage.warning('请至少提供任务ID、设备路径或文件路径之一')
    return
  }

  try {
    const params: any = {}
    if (verifyForm.value.task_id) params.task_id = verifyForm.value.task_id
    if (verifyForm.value.device_path) params.device_path = verifyForm.value.device_path
    if (verifyForm.value.file_path) params.file_path = verifyForm.value.file_path
    if (verifyForm.value.tools.length > 0) params.tools = verifyForm.value.tools

    const response = await api.post('/verification/verify', null, { params })
    report.value = response.data
    ElMessage.success('验证完成')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '验证失败')
  }
}

onMounted(() => {
  loadTools()
})
</script>

<style scoped>
.verification-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.report-card {
  margin-top: 20px;
}

.summary-section,
.recommendation-section {
  margin: 20px 0;
}

.summary-section h3,
.recommendation-section h3 {
  margin-bottom: 10px;
  color: #303133;
}

.summary-section p,
.recommendation-section p {
  color: #606266;
  line-height: 1.6;
}

.detailed-results {
  margin-top: 20px;
}

.detailed-results h3 {
  margin-bottom: 15px;
  color: #303133;
}
</style>


