<template>
  <div class="system-config-page">
    <el-tabs v-model="activeTab">
      <!-- 系统配置 -->
      <el-tab-pane label="系统配置" name="config">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>系统配置</span>
              <el-button type="primary" @click="handleCreateConfig" v-if="isAdmin">
                <el-icon><Plus /></el-icon>
                创建配置
              </el-button>
            </div>
          </template>

          <el-table :data="configs" v-loading="configLoading" style="width: 100%">
            <el-table-column prop="config_key" label="配置键" />
            <el-table-column prop="config_value" label="配置值" show-overflow-tooltip />
            <el-table-column prop="config_type" label="类型" width="100" />
            <el-table-column prop="description" label="描述" show-overflow-tooltip />
            <el-table-column prop="is_public" label="公开" width="80">
              <template #default="{ row }">
                <el-tag :type="row.is_public ? 'success' : 'info'">
                  {{ row.is_public ? '是' : '否' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" v-if="isAdmin">
              <template #default="{ row }">
                <el-button link type="primary" @click="handleEditConfig(row)">编辑</el-button>
                <el-button link type="danger" @click="handleDeleteConfig(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- Logo管理 -->
      <el-tab-pane label="Logo管理" name="logo">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Logo管理</span>
            </div>
          </template>

          <el-row :gutter="20">
            <!-- Header Logo -->
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>Header Logo（界面左上角）</span>
                </template>
                <div class="logo-upload">
                  <div v-if="headerLogo" class="logo-preview">
                    <img :src="getLogoUrl(headerLogo.id)" alt="Header Logo" />
                    <div class="logo-info">
                      <p>文件名: {{ headerLogo.file_name }}</p>
                      <p>大小: {{ formatFileSize(headerLogo.file_size) }}</p>
                    </div>
                  </div>
                  <el-upload
                    v-if="isAdmin"
                    :http-request="handleHeaderLogoUpload"
                    :before-upload="beforeLogoUpload"
                    accept="image/png,image/jpeg,image/jpg,image/gif,image/svg+xml"
                    :show-file-list="false"
                  >
                    <el-button type="primary">
                      <el-icon><Upload /></el-icon>
                      {{ headerLogo ? '更换Logo' : '上传Logo' }}
                    </el-button>
                  </el-upload>
                  <el-button
                    v-if="isAdmin && headerLogo"
                    type="danger"
                    @click="handleDeleteLogo(headerLogo.id)"
                    style="margin-left: 10px"
                  >
                    删除
                  </el-button>
                </div>
              </el-card>
            </el-col>

            <!-- Favicon -->
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>Favicon（网页标签）</span>
                </template>
                <div class="logo-upload">
                  <div v-if="faviconLogo" class="logo-preview">
                    <img :src="getLogoUrl(faviconLogo.id)" alt="Favicon" />
                    <div class="logo-info">
                      <p>文件名: {{ faviconLogo.file_name }}</p>
                      <p>大小: {{ formatFileSize(faviconLogo.file_size) }}</p>
                    </div>
                  </div>
                  <el-upload
                    v-if="isAdmin"
                    :http-request="handleFaviconUpload"
                    :before-upload="beforeFaviconUpload"
                    accept="image/png,image/x-icon,image/vnd.microsoft.icon,image/svg+xml"
                    :show-file-list="false"
                  >
                    <el-button type="primary">
                      <el-icon><Upload /></el-icon>
                      {{ faviconLogo ? '更换Logo' : '上传Logo' }}
                    </el-button>
                  </el-upload>
                  <el-button
                    v-if="isAdmin && faviconLogo"
                    type="danger"
                    @click="handleDeleteLogo(faviconLogo.id)"
                    style="margin-left: 10px"
                  >
                    删除
                  </el-button>
                </div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <!-- 配置编辑对话框 -->
    <el-dialog
      v-model="configDialogVisible"
      :title="configDialogTitle"
      width="600px"
      @close="resetConfigForm"
    >
      <el-form :model="configForm" :rules="configRules" ref="configFormRef" label-width="100px">
        <el-form-item label="配置键" prop="config_key">
          <el-input v-model="configForm.config_key" :disabled="isEditConfig" />
        </el-form-item>
        <el-form-item label="配置值" prop="config_value">
          <el-input
            v-model="configForm.config_value"
            type="textarea"
            :rows="4"
            placeholder="JSON格式请使用双引号"
          />
        </el-form-item>
        <el-form-item label="类型" prop="config_type">
          <el-select v-model="configForm.config_type" style="width: 100%">
            <el-option label="字符串" value="string" />
            <el-option label="JSON" value="json" />
            <el-option label="布尔值" value="boolean" />
            <el-option label="数字" value="number" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="configForm.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="公开" prop="is_public">
          <el-switch v-model="configForm.is_public" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="configDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfigSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import { Plus, Upload } from '@element-plus/icons-vue'
import api from '@/services/api'
import type { SystemConfig, SystemLogo } from '@/types'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const isAdmin = computed(() => authStore.user?.role === 'admin')

const activeTab = ref('config')
const configLoading = ref(false)
const configs = ref<SystemConfig[]>([])
const headerLogo = ref<SystemLogo | null>(null)
const faviconLogo = ref<SystemLogo | null>(null)

const configDialogVisible = ref(false)
const isEditConfig = ref(false)
const currentConfigKey = ref<string | null>(null)

const configForm = ref({
  config_key: '',
  config_value: '',
  config_type: 'string',
  description: '',
  is_public: false
})

const configFormRef = ref<FormInstance>()

const configRules: FormRules = {
  config_key: [{ required: true, message: '请输入配置键', trigger: 'blur' }],
  config_type: [{ required: true, message: '请选择类型', trigger: 'change' }]
}

const configDialogTitle = computed(() => (isEditConfig.value ? '编辑配置' : '创建配置'))

const handleHeaderLogoUpload = async (options: any) => {
  await handleLogoUpload(options.file, 'header')
}

const handleFaviconUpload = async (options: any) => {
  await handleLogoUpload(options.file, 'favicon')
}

const handleLogoUpload = async (file: File, logoType: string) => {
  const formData = new FormData()
  formData.append('logo_type', logoType)
  formData.append('file', file)

  try {
    const response = await api.post('/system/logos', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    ElMessage.success('Logo上传成功')
    await loadLogos()
    // 如果是favicon，更新页面favicon
    if (logoType === 'favicon') {
      updateFavicon(response.data.id)
    }
    // 如果是header logo，通知MainLayout更新logo
    if (logoType === 'header') {
      // 触发自定义事件，通知MainLayout更新logo
      window.dispatchEvent(new CustomEvent('logo-updated', { 
        detail: { logoType: 'header' } 
      }))
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || 'Logo上传失败')
  }
}

const loadConfigs = async () => {
  configLoading.value = true
  try {
    const response = await api.get('/system/configs')
    configs.value = response.data
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '加载配置失败')
  } finally {
    configLoading.value = false
  }
}

const loadLogos = async () => {
  try {
    const response = await api.get('/system/logos')
    const logos = response.data
    headerLogo.value = logos.find((l: SystemLogo) => l.logo_type === 'header' && l.is_active) || null
    faviconLogo.value = logos.find((l: SystemLogo) => l.logo_type === 'favicon' && l.is_active) || null
    
    // 更新favicon
    if (faviconLogo.value) {
      updateFavicon(faviconLogo.value.id)
    }
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '加载Logo失败')
  }
}

const updateFavicon = (logoId: number) => {
  const link = document.querySelector("link[rel*='icon']") as HTMLLinkElement || document.createElement('link')
  link.type = 'image/x-icon'
  link.rel = 'shortcut icon'
  link.href = `/api/system/logos/${logoId}/file`
  document.getElementsByTagName('head')[0].appendChild(link)
}

const getLogoUrl = (logoId: number) => {
  return `/api/system/logos/${logoId}/file`
}

const formatFileSize = (size?: number) => {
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

const handleCreateConfig = () => {
  isEditConfig.value = false
  currentConfigKey.value = null
  resetConfigForm()
  configDialogVisible.value = true
}

const handleEditConfig = (row: SystemConfig) => {
  isEditConfig.value = true
  currentConfigKey.value = row.config_key
  configForm.value = {
    config_key: row.config_key,
    config_value: row.config_value || '',
    config_type: row.config_type,
    description: row.description || '',
    is_public: row.is_public
  }
  configDialogVisible.value = true
}

const handleConfigSubmit = async () => {
  if (!configFormRef.value) return
  await configFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEditConfig.value && currentConfigKey.value) {
          await api.put(`/system/configs/${currentConfigKey.value}`, {
            config_value: configForm.value.config_value,
            config_type: configForm.value.config_type,
            description: configForm.value.description,
            is_public: configForm.value.is_public
          })
          ElMessage.success('更新成功')
        } else {
          await api.post('/system/configs', configForm.value)
          ElMessage.success('创建成功')
        }
        configDialogVisible.value = false
        loadConfigs()
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '操作失败')
      }
    }
  })
}

const handleDeleteConfig = async (row: SystemConfig) => {
  try {
    await ElMessageBox.confirm('确定要删除该配置吗？', '提示', {
      type: 'warning'
    })
    await api.delete(`/system/configs/${row.config_key}`)
    ElMessage.success('删除成功')
    loadConfigs()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

const beforeLogoUpload = (file: File) => {
  const isValidType = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/svg+xml'].includes(file.type)
  const isLt10M = file.size / 1024 / 1024 < 10

  if (!isValidType) {
    ElMessage.error('Logo只能是 PNG/JPEG/GIF/SVG 格式!')
    return false
  }
  if (!isLt10M) {
    ElMessage.error('Logo大小不能超过 10MB!')
    return false
  }
  return true
}

const beforeFaviconUpload = (file: File) => {
  const isValidType = ['image/png', 'image/x-icon', 'image/vnd.microsoft.icon', 'image/svg+xml'].includes(file.type)
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isValidType) {
    ElMessage.error('Favicon只能是 PNG/ICO/SVG 格式!')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('Favicon大小不能超过 2MB!')
    return false
  }
  return true
}


const handleDeleteLogo = async (logoId: number) => {
  try {
    await ElMessageBox.confirm('确定要删除该Logo吗？', '提示', {
      type: 'warning'
    })
    await api.delete(`/system/logos/${logoId}`)
    ElMessage.success('删除成功')
    await loadLogos()
  } catch (error: any) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}

const resetConfigForm = () => {
  configForm.value = {
    config_key: '',
    config_value: '',
    config_type: 'string',
    description: '',
    is_public: false
  }
  configFormRef.value?.clearValidate()
}

onMounted(() => {
  if (isAdmin.value) {
    loadConfigs()
    loadLogos()
  }
})
</script>

<style scoped>
.system-config-page {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo-upload {
  text-align: center;
}

.logo-preview {
  margin-bottom: 20px;
}

.logo-preview img {
  max-width: 200px;
  max-height: 100px;
  border: 1px solid #ddd;
  padding: 10px;
  background: #fff;
}

.logo-info {
  margin-top: 10px;
  font-size: 12px;
  color: #666;
}

.logo-info p {
  margin: 5px 0;
}
</style>

