<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <div class="card-header">
          <h2>数据销毁系统</h2>
        </div>
      </template>
      <el-form
        ref="loginFormRef"
        :model="loginForm"
        :rules="rules"
        label-width="80px"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item label="验证码" prop="captcha_code">
          <div class="captcha-container">
            <el-input
              v-model="loginForm.captcha_code"
              placeholder="请输入验证码"
              style="flex: 1; margin-right: 10px"
              @keyup.enter="handleLogin"
            />
            <div class="captcha-image-wrapper">
              <img
                :src="captchaImageUrl"
                alt="验证码"
                class="captcha-image"
                @click="refreshCaptcha"
                title="点击刷新验证码"
              />
              <el-button
                link
                type="primary"
                size="small"
                @click="refreshCaptcha"
                class="refresh-btn"
              >
                刷新
              </el-button>
            </div>
          </div>
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleLogin"
            style="width: 100%"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()

const loginFormRef = ref<FormInstance>()
const loading = ref(false)
const captchaImageUrl = ref('')
const captchaId = ref('')

const loginForm = reactive({
  username: '',
  password: '',
  captcha_id: '',
  captcha_code: ''
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ],
  captcha_code: [
    { required: true, message: '请输入验证码', trigger: 'blur' }
  ]
}

// 获取验证码
const refreshCaptcha = async () => {
  try {
    const response = await api.get('/auth/captcha', {
      responseType: 'blob'
    })
    
    // 从响应头获取验证码ID
    const newCaptchaId = response.headers['x-captcha-id']
    if (newCaptchaId) {
      captchaId.value = newCaptchaId
      loginForm.captcha_id = newCaptchaId
    }
    
    // 创建图片URL
    const blob = new Blob([response.data], { type: 'image/png' })
    captchaImageUrl.value = URL.createObjectURL(blob)
    
    // 清空验证码输入
    loginForm.captcha_code = ''
  } catch (error) {
    ElMessage.error('获取验证码失败，请刷新页面重试')
  }
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      // 确保有验证码ID
      if (!loginForm.captcha_id) {
        ElMessage.warning('请先获取验证码')
        await refreshCaptcha()
        return
      }
      
      loading.value = true
      try {
        await authStore.login(loginForm)
        ElMessage.success('登录成功')
        router.push('/')
      } catch (error: any) {
        const errorMessage = error.response?.data?.detail || '登录失败'
        ElMessage.error(errorMessage)
        // 登录失败后刷新验证码
        await refreshCaptcha()
      } finally {
        loading.value = false
      }
    }
  })
}

// 组件挂载时获取验证码
onMounted(() => {
  refreshCaptcha()
})
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 400px;
}

.card-header {
  text-align: center;
}

.card-header h2 {
  margin: 0;
  color: #303133;
}

.captcha-container {
  display: flex;
  align-items: center;
  width: 100%;
}

.captcha-image-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.captcha-image {
  width: 120px;
  height: 40px;
  cursor: pointer;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  user-select: none;
}

.captcha-image:hover {
  border-color: #409eff;
}

.refresh-btn {
  padding: 0;
  font-size: 12px;
}
</style>





