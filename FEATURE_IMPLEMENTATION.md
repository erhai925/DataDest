# 新功能实现文档

## 实现日期
2024年

## 新增功能概述

本次更新实现了4个主要功能模块：

### 1. 销毁执行模块分类 ✅

将销毁执行模块分为三类：

#### 1.1 物理销毁工具 (`backend/app/core/physical_destruction.py`)
- **消磁 (Degaussing)**: 针对硬盘等磁性存储设备
- **粉碎 (Shredding)**: 物理粉碎设备
- **通用接口**: `physical_destroy()` 方法

**主要方法**:
- `degauss(device_path, device_type)`: 消磁处理
- `shred_device(device_path, shred_level)`: 物理粉碎
- `physical_destroy(device_path, method)`: 通用物理销毁接口

#### 1.2 逻辑销毁工具 (`backend/app/core/destruction_engine.py`)
- **覆写**: 单次/多次覆写、DoD标准、NIST标准
- **加密密钥销毁**: Crypto Erase（适用于SSD）
- **文件删除**: 快速删除

**已实现方法**:
- `destroy_file()`: 文件销毁
- `destroy_directory()`: 目录销毁
- `crypto_erase()`: 加密密钥销毁

#### 1.3 远程销毁服务 (`backend/app/core/remote_destruction.py`)
- **远程命令发送**: 通过TCP连接发送销毁命令
- **设备在线验证**: 检查远程设备是否在线
- **任务取消**: 支持取消远程销毁任务

**主要方法**:
- `send_destruction_command()`: 发送远程销毁命令
- `verify_remote_device()`: 验证远程设备在线状态
- `cancel_remote_destruction()`: 取消远程销毁任务

**使用场景**: 适用于笔记本电脑等移动设备

---

### 2. 销毁验证模块 ✅

**文件**: `backend/app/core/verification_engine.py`

使用常见数据恢复工具验证数据是否已彻底销毁：

#### 支持的验证工具
- **TestDisk**: 数据恢复工具
- **PhotoRec**: 文件恢复工具
- **Foremost**: 文件恢复工具
- **Scalpel**: 文件恢复工具

#### 主要功能
- `verify_destruction()`: 执行销毁验证
- `generate_verification_report()`: 生成详细验证报告

#### 验证报告内容
- 使用的工具列表
- 每个工具的检测结果
- 可恢复文件列表
- 可恢复数据大小
- 验证总结和建议

#### API接口 (`backend/app/api/verification.py`)
- `POST /api/verification/verify`: 执行销毁验证
- `GET /api/verification/tools`: 获取可用验证工具列表

---

### 3. 用户管理模块 ✅

**文件**: `backend/app/api/users.py`

完整的用户管理功能，包括：

#### 功能列表
- ✅ 用户列表查询（支持角色、部门、状态过滤）
- ✅ 用户详情查看
- ✅ 创建新用户（仅管理员）
- ✅ 更新用户信息
- ✅ 修改用户密码
- ✅ 激活/禁用用户（仅管理员）
- ✅ 删除用户（仅管理员）

#### 权限控制
- 普通用户只能查看和修改自己的信息
- 管理员可以管理所有用户
- 普通用户不能修改角色和激活状态

#### API接口
- `GET /api/users`: 获取用户列表
- `GET /api/users/{user_id}`: 获取用户详情
- `POST /api/users`: 创建用户
- `PUT /api/users/{user_id}`: 更新用户信息
- `PUT /api/users/{user_id}/password`: 修改密码
- `PUT /api/users/{user_id}/activate`: 激活/禁用用户
- `DELETE /api/users/{user_id}`: 删除用户

#### Schema更新
- `UserUpdate`: 用户更新Schema
- `UserPasswordUpdate`: 密码更新Schema

---

### 4. 系统配置模块 ✅

**文件**: 
- `backend/app/models/system_config.py`: 数据模型
- `backend/app/schemas/system_config.py`: Schema定义
- `backend/app/api/system_config.py`: API接口

#### 4.1 系统配置管理
- 配置键值对存储
- 支持多种配置类型（string/json/boolean/number）
- 公开/私有配置区分
- 完整的CRUD操作

#### 4.2 Logo管理
- **Header Logo**: 界面左上角Logo
- **Favicon**: 网页标签小Logo
- 支持多种图片格式（PNG、JPEG、GIF、SVG、ICO）
- 文件上传和存储
- 激活/禁用Logo

#### API接口

**配置管理**:
- `GET /api/system/configs`: 获取配置列表
- `GET /api/system/configs/{config_key}`: 获取配置
- `POST /api/system/configs`: 创建配置
- `PUT /api/system/configs/{config_key}`: 更新配置
- `DELETE /api/system/configs/{config_key}`: 删除配置

**Logo管理**:
- `GET /api/system/logos`: 获取Logo列表
- `POST /api/system/logos`: 上传Logo
- `GET /api/system/logos/{logo_id}/file`: 获取Logo文件
- `GET /api/system/logos/active/{logo_type}`: 获取激活的Logo（公开接口）
- `DELETE /api/system/logos/{logo_id}`: 删除Logo

#### Logo上传说明
- Logo存储在 `uploads/logos/` 目录
- 上传新Logo会自动禁用同类型的旧Logo
- 支持的文件类型：
  - Header: PNG, JPEG, JPG, GIF, SVG
  - Favicon: PNG, ICO, SVG

---

## 数据库模型更新

### 新增模型

1. **SystemConfig** (`app/models/system_config.py`)
   - 系统配置表
   - 字段：config_key, config_value, config_type, description, is_public

2. **SystemLogo** (`app/models/system_config.py`)
   - Logo存储表
   - 字段：logo_type, file_path, file_name, file_size, mime_type, uploaded_by, is_active

### 模型更新

1. **AuditLog** (`app/models/audit_log.py`)
   - 新增 `CREATE_USER` 审计操作类型

---

## 路由注册

所有新路由已在 `app/main.py` 中注册：

```python
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(system_config.router, prefix="/api/system", tags=["系统配置"])
app.include_router(verification.router, prefix="/api/verification", tags=["销毁验证"])
```

---

## 任务执行更新

`app/api/tasks.py` 中的 `execute_task` 函数已更新，支持：

1. **物理销毁**: 自动识别物理销毁方法（消磁、粉碎）
2. **远程销毁**: 自动识别远程设备（服务器、虚拟机）
3. **逻辑销毁**: 保持原有功能（覆写、加密密钥销毁等）

---

## 文件结构

### 新增文件

**后端核心模块**:
- `backend/app/core/physical_destruction.py` - 物理销毁工具
- `backend/app/core/remote_destruction.py` - 远程销毁服务
- `backend/app/core/verification_engine.py` - 销毁验证引擎

**后端API**:
- `backend/app/api/users.py` - 用户管理API
- `backend/app/api/system_config.py` - 系统配置API
- `backend/app/api/verification.py` - 销毁验证API

**数据模型**:
- `backend/app/models/system_config.py` - 系统配置模型

**Schema**:
- `backend/app/schemas/system_config.py` - 系统配置Schema

### 更新文件

- `backend/app/main.py` - 注册新路由
- `backend/app/api/tasks.py` - 支持新销毁类型
- `backend/app/schemas/user.py` - 添加UserUpdate和UserPasswordUpdate
- `backend/app/models/audit_log.py` - 添加CREATE_USER操作类型

---

## 使用说明

### 1. 物理销毁

```python
from app.core.physical_destruction import PhysicalDestructionTool

# 消磁
result = PhysicalDestructionTool.degauss("/dev/sda", "hdd")

# 粉碎
result = PhysicalDestructionTool.shred_device("/dev/sda", shred_level=5)
```

### 2. 远程销毁

```python
from app.core.remote_destruction import RemoteDestructionService

service = RemoteDestructionService()
result = service.send_destruction_command(
    target_ip="192.168.1.100",
    target_port=8888,
    device_path="/data",
    method="overwrite",
    rounds=3
)
```

### 3. 销毁验证

```python
from app.core.verification_engine import VerificationEngine

engine = VerificationEngine()
result = engine.verify_destruction(
    device_path="/dev/sda",
    tools=["testdisk", "photorec"]
)
report = engine.generate_verification_report(result)
```

### 4. 用户管理

通过API接口进行用户管理，需要管理员权限。

### 5. 系统配置和Logo

- 通过 `/api/system/configs` 管理系统配置
- 通过 `/api/system/logos` 上传和管理Logo
- Logo文件通过 `/api/system/logos/active/{logo_type}` 公开访问

---

## 注意事项

1. **物理销毁工具**: 需要实际硬件设备支持，当前为框架实现
2. **远程销毁服务**: 需要目标设备运行销毁代理服务
3. **验证工具**: 需要系统安装相应的数据恢复工具（testdisk、photorec等）
4. **Logo存储**: Logo文件存储在 `uploads/logos/` 目录，需要确保目录可写
5. **权限控制**: 用户管理和系统配置需要管理员权限

---

## 后续工作

- [ ] 前端页面实现（用户管理、系统配置、验证报告）
- [ ] Logo在前端界面的显示
- [ ] 远程销毁代理服务的实现
- [ ] 物理销毁设备的集成
- [ ] 验证工具的安装和配置文档

---

## 测试建议

1. **用户管理**: 测试用户CRUD操作和权限控制
2. **系统配置**: 测试配置管理和Logo上传
3. **销毁验证**: 测试验证工具的执行和报告生成
4. **销毁执行**: 测试物理销毁、远程销毁和逻辑销毁的集成


