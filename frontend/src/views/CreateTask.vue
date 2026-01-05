<template>
  <div class="create-task">
    <el-card>
      <template #header>
        <span>创建销毁任务</span>
      </template>
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="120px"
      >
        <el-form-item label="任务名称" prop="task_name">
          <el-input v-model="form.task_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="任务描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入任务描述"
          />
        </el-form-item>
        <el-form-item label="数据类型" prop="data_type">
          <el-select v-model="form.data_type" placeholder="请选择数据类型" style="width: 100%">
            <el-option label="机械硬盘" value="hdd" />
            <el-option label="固态硬盘" value="ssd" />
            <el-option label="U盘" value="usb" />
            <el-option label="移动硬盘" value="external_hdd" />
            <el-option label="服务器" value="server" />
            <el-option label="虚拟机" value="vm" />
            <el-option label="云存储" value="cloud_storage" />
            <el-option label="数据库" value="database" />
            <el-option label="日志文件" value="log_file" />
            <el-option label="缓存" value="cache" />
          </el-select>
        </el-form-item>
        <el-form-item label="数据敏感级别" prop="data_sensitivity">
          <el-radio-group v-model="form.data_sensitivity">
            <el-radio label="normal">普通</el-radio>
            <el-radio label="sensitive">敏感</el-radio>
            <el-radio label="highly_sensitive">高密级</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="销毁方法" prop="destruction_method">
          <el-select 
            v-model="form.destruction_method" 
            placeholder="请选择销毁方法（可选，系统将自动匹配）" 
            style="width: 100%"
            clearable
          >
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
              <el-option 
                label="远程销毁 (Remote Destruction)" 
                value="remote_destruction"
                :disabled="!isRemoteDevice"
              />
            </el-option-group>
          </el-select>
          <div class="form-tip" v-if="isRemoteDevice && !form.destruction_method">
            提示：服务器/虚拟机类型将自动使用远程销毁服务，请在设备ID中输入目标IP地址
          </div>
          <div class="form-tip" v-if="!form.destruction_method && !isRemoteDevice">
            提示：如不选择，系统将根据数据类型和敏感级别自动匹配销毁方法
          </div>
        </el-form-item>
        <el-form-item label="设备ID" prop="device_id">
          <el-input 
            v-model="form.device_id" 
            :placeholder="isRemoteDevice ? '请输入设备IP地址（格式：IP:端口 或 IP）' : '请输入设备ID（可选）'" 
          />
          <div class="form-tip" v-if="isRemoteDevice">
            远程销毁：请输入目标设备的IP地址，如 192.168.1.100:8888 或 192.168.1.100
          </div>
        </el-form-item>
        <el-form-item label="数据路径" prop="data_path">
          <el-input v-model="form.data_path" placeholder="请输入数据路径" />
        </el-form-item>
        <el-form-item label="数据大小(GB)" prop="data_size">
          <el-input-number v-model="form.data_size" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item label="部门" prop="department">
          <el-input v-model="form.department" placeholder="请输入部门（可选）" />
        </el-form-item>
        <el-form-item label="项目" prop="project">
          <el-input v-model="form.project" placeholder="请输入项目（可选）" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="submitForm">提交</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import api from '@/services/api'

const router = useRouter()
const formRef = ref<FormInstance>()
const loading = ref(false)

const form = reactive({
  task_name: '',
  description: '',
  data_type: '',
  data_sensitivity: 'normal',
  destruction_method: '' as string | undefined,
  device_id: '',
  data_path: '',
  data_size: undefined as number | undefined,
  department: '',
  project: '',
  data_tags: [] as string[]
})

// 判断是否为远程设备类型
const isRemoteDevice = computed(() => {
  return form.data_type === 'server' || form.data_type === 'vm'
})

const rules: FormRules = {
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  data_type: [{ required: true, message: '请选择数据类型', trigger: 'change' }],
  data_sensitivity: [{ required: true, message: '请选择敏感级别', trigger: 'change' }]
}

const submitForm = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        await api.post('/tasks', form)
        ElMessage.success('任务创建成功')
        router.push('/tasks')
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || '创建失败')
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.create-task {
  max-width: 800px;
  margin: 0 auto;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
  line-height: 1.5;
}
</style>





