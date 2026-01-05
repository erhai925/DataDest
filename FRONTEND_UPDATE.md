# 前端页面更新文档

## 更新日期
2024年

## 更新内容

本次更新为前端添加了3个新页面和Logo显示功能，完整实现了后端新增功能的用户界面。

---

## 新增页面

### 1. 用户管理页面 (`Users.vue`) ✅

**路径**: `/users`

**功能**:
- ✅ 用户列表展示（支持分页）
- ✅ 用户搜索和筛选（按角色、部门、状态）
- ✅ 创建新用户（仅管理员）
- ✅ 编辑用户信息
- ✅ 修改用户密码
- ✅ 激活/禁用用户（仅管理员）
- ✅ 删除用户（仅管理员）

**权限控制**:
- 仅管理员可见和使用
- 普通用户只能查看和修改自己的信息

**主要特性**:
- 响应式表格展示
- 表单验证
- 操作确认对话框
- 实时状态更新

---

### 2. 系统配置页面 (`SystemConfig.vue`) ✅

**路径**: `/system-config`

**功能**:
- ✅ 系统配置管理（Tab页）
  - 配置列表展示
  - 创建/编辑/删除配置
  - 配置类型支持（string/json/boolean/number）
  - 公开/私有配置区分
- ✅ Logo管理（Tab页）
  - Header Logo上传和管理（界面左上角）
  - Favicon上传和管理（网页标签）
  - Logo预览
  - Logo删除

**权限控制**:
- 仅管理员可见和使用

**主要特性**:
- Tab切换界面
- 文件上传组件
- Logo预览功能
- 自动更新页面favicon和header logo

---

### 3. 销毁验证页面 (`Verification.vue`) ✅

**路径**: `/verification`

**功能**:
- ✅ 销毁验证执行
  - 支持通过任务ID验证
  - 支持通过设备路径验证
  - 支持通过文件路径验证
  - 可选择验证工具
- ✅ 验证报告展示
  - 验证结果摘要
  - 工具使用情况
  - 可恢复文件统计
  - 详细工具结果
  - 验证建议
- ✅ 可用工具列表
  - 显示所有验证工具
  - 工具安装状态
  - 工具命令信息

**权限控制**:
- 管理员、审计员、操作员可见

**主要特性**:
- 灵活的验证输入方式
- 详细的验证报告
- 工具状态检查
- 可恢复文件列表展示

---

## 更新的组件

### 1. 主布局 (`MainLayout.vue`) ✅

**更新内容**:
- ✅ Logo显示区域
  - 支持从后端加载Header Logo
  - 自动显示上传的Logo图片
  - 无Logo时显示默认文本
- ✅ 新增菜单项
  - 用户管理（仅管理员）
  - 销毁验证（管理员/审计员）
  - 系统配置（仅管理员）

**Logo显示逻辑**:
```typescript
// 页面加载时自动获取激活的Header Logo
const loadHeaderLogo = async () => {
  const response = await api.get('/system/logos', {
    params: { logo_type: 'header' }
  })
  const activeLogo = logos.find(l => l.is_active)
  if (activeLogo) {
    headerLogoUrl.value = `/api/system/logos/${activeLogo.id}/file`
  }
}
```

---

### 2. 应用根组件 (`App.vue`) ✅

**更新内容**:
- ✅ 动态Favicon加载
  - 页面加载时自动获取激活的Favicon
  - 自动更新页面标签图标

**Favicon更新逻辑**:
```typescript
const loadFavicon = async () => {
  const response = await api.get('/system/logos', {
    params: { logo_type: 'favicon' }
  })
  const activeLogo = logos.find(l => l.is_active)
  if (activeLogo) {
    // 更新页面favicon
    const link = document.querySelector("link[rel*='icon']") || document.createElement('link')
    link.href = `/api/system/logos/${activeLogo.id}/file`
    document.head.appendChild(link)
  }
}
```

---

### 3. 路由配置 (`router/index.ts`) ✅

**新增路由**:
```typescript
{
  path: 'users',
  name: 'Users',
  component: () => import('@/views/Users.vue')
},
{
  path: 'verification',
  name: 'Verification',
  component: () => import('@/views/Verification.vue')
},
{
  path: 'system-config',
  name: 'SystemConfig',
  component: () => import('@/views/SystemConfig.vue')
}
```

---

### 4. 类型定义 (`types/index.ts`) ✅

**新增类型**:
- `SystemConfig`: 系统配置接口
- `SystemLogo`: Logo接口
- `VerificationReport`: 验证报告接口
- `VerificationTool`: 验证工具接口

---

## 文件结构

### 新增文件

- `frontend/src/views/Users.vue` - 用户管理页面
- `frontend/src/views/SystemConfig.vue` - 系统配置页面
- `frontend/src/views/Verification.vue` - 销毁验证页面

### 更新文件

- `frontend/src/layouts/MainLayout.vue` - 添加Logo显示和菜单项
- `frontend/src/router/index.ts` - 添加新路由
- `frontend/src/types/index.ts` - 添加新类型定义
- `frontend/src/App.vue` - 添加Favicon动态加载

---

## 功能特性

### Logo管理

1. **Header Logo**
   - 显示在界面左上角
   - 支持PNG、JPEG、GIF、SVG格式
   - 上传后自动刷新页面显示

2. **Favicon**
   - 显示在浏览器标签页
   - 支持PNG、ICO、SVG格式
   - 上传后自动更新，无需刷新

### 用户管理

- 完整的CRUD操作
- 权限控制（仅管理员）
- 密码修改（支持管理员直接修改和用户自己修改）
- 用户状态管理（激活/禁用）

### 系统配置

- 键值对配置管理
- 多种配置类型支持
- 公开/私有配置区分
- 配置描述和说明

### 销毁验证

- 多种验证方式（任务ID/设备路径/文件路径）
- 多工具验证支持
- 详细的验证报告
- 工具状态检查

---

## 使用说明

### 1. 用户管理

1. 以管理员身份登录
2. 访问"用户管理"菜单
3. 可以创建、编辑、删除用户
4. 可以修改用户密码和状态

### 2. 系统配置

1. 以管理员身份登录
2. 访问"系统配置"菜单
3. 在"系统配置"Tab中管理配置项
4. 在"Logo管理"Tab中上传和管理Logo

### 3. 销毁验证

1. 以管理员/审计员/操作员身份登录
2. 访问"销毁验证"菜单
3. 输入验证目标（任务ID/设备路径/文件路径）
4. 选择验证工具（可选）
5. 点击"执行验证"查看报告

---

## 注意事项

1. **Logo上传**:
   - Header Logo建议尺寸：200x60px
   - Favicon建议尺寸：32x32px或16x16px
   - 文件大小限制：Header Logo < 10MB，Favicon < 2MB

2. **权限控制**:
   - 用户管理和系统配置仅管理员可见
   - 销毁验证需要管理员/审计员/操作员权限

3. **验证工具**:
   - 需要在服务器上安装相应的数据恢复工具
   - 工具未安装时会显示"未安装"标签

4. **API调用**:
   - 所有API调用都包含认证token
   - 错误处理已集成到各个组件中

---

## 后续优化建议

- [ ] 添加用户导入/导出功能
- [ ] 添加配置导入/导出功能
- [ ] 优化验证报告的展示方式
- [ ] 添加Logo裁剪和预览功能
- [ ] 添加批量操作功能
- [ ] 优化移动端适配

---

## 测试建议

1. **用户管理**:
   - 测试用户CRUD操作
   - 测试权限控制
   - 测试密码修改功能

2. **系统配置**:
   - 测试配置管理功能
   - 测试Logo上传和显示
   - 测试Favicon更新

3. **销毁验证**:
   - 测试各种验证方式
   - 测试验证报告展示
   - 测试工具状态检查

---

## 完成状态

✅ 所有前端页面已实现
✅ 所有功能已集成
✅ 路由已配置
✅ 类型定义已更新
✅ Logo显示功能已实现
✅ 权限控制已实现

前端更新工作已完成！


