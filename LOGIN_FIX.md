# 登录问题修复记录

## 问题描述
用户名和密码输入正确，但登录失败。

## 根本原因
前端使用 `FormData` 发送 `multipart/form-data` 格式的数据，但 FastAPI 的 `OAuth2PasswordRequestForm` 期望的是 `application/x-www-form-urlencoded` 格式。

## 修复方案

### 1. 修复前端登录请求格式
**文件**: `frontend/src/stores/auth.ts`

**修改前**:
```typescript
const formData = new FormData()
formData.append('username', credentials.username)
formData.append('password', credentials.password)

const response = await api.post('/auth/login', formData, {
  headers: { 'Content-Type': 'multipart/form-data' }
})
```

**修改后**:
```typescript
// OAuth2PasswordRequestForm 需要 application/x-www-form-urlencoded 格式
const params = new URLSearchParams()
params.append('username', credentials.username)
params.append('password', credentials.password)

const response = await api.post('/auth/login', params, {
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
})
```

### 2. 添加备选 JSON 登录端点
**文件**: `backend/app/api/auth.py`

添加了 `/api/auth/login/json` 端点，支持 JSON 格式的登录请求，作为备选方案。

## 验证步骤

### 1. 确认用户已创建
```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 test_login.py
```

如果用户不存在，运行：
```bash
python3 -m app.utils.init_db
```

### 2. 测试登录
1. 启动后端服务
2. 启动前端服务
3. 使用以下凭据登录：
   - 用户名: `admin`
   - 密码: `admin123`

### 3. 如果仍然失败
检查浏览器开发者工具的 Network 标签：
- 查看登录请求的格式是否正确
- 查看服务器返回的错误信息
- 确认请求头 `Content-Type` 为 `application/x-www-form-urlencoded`

## 备选方案

如果 URL-encoded 格式仍有问题，可以使用 JSON 格式登录端点：

修改 `frontend/src/stores/auth.ts`:
```typescript
const response = await api.post('/auth/login/json', {
  username: credentials.username,
  password: credentials.password
})
```

## 常见问题

### Q: 提示"用户名或密码错误"
A: 
1. 确认用户已创建：运行 `python3 test_login.py`
2. 确认密码正确：默认密码是 `admin123`
3. 检查数据库中的用户是否激活：`is_active` 应为 `True`

### Q: 提示"用户已被禁用"
A: 检查数据库中的用户 `is_active` 字段，确保为 `True`

### Q: CORS 错误
A: 检查后端 `app/core/config.py` 中的 `CORS_ORIGINS` 配置，确保包含前端地址




