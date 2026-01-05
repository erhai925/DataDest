# 后端启动问题修复记录

## 已修复的问题

### 1. `app/schemas/policy.py` - 缺少 datetime 导入
**问题**: `DestructionPolicy` 类中使用了 `datetime` 类型但未导入
**修复**: 添加 `from datetime import datetime`

### 2. `app/api/tasks.py` - 缺少 DestructionMethod 导入
**问题**: 在 `execute_task` 函数中使用了 `DestructionMethod.CRYPTO_ERASE` 但未导入
**修复**: 在导入语句中添加 `DestructionMethod`:
```python
from app.models.task import DestructionTask, TaskStatus, DestructionMethod
```

### 3. `app/api/audit.py` - 完善导入
**修复**: 添加了 `get_current_user` 导入以确保完整性

### 4. `app/models/policy.py` - 缺少 ForeignKey 导入
**问题**: 使用了 `ForeignKey` 但未从 sqlalchemy 导入
**修复**: 添加 `ForeignKey` 到导入语句:
```python
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Enum, ForeignKey
```

### 5. `app/models/__init__.py` - 循环导入问题
**问题**: 在 `__init__.py` 中导入所有模型会导致循环导入
**修复**: 移除了模型导入，只保留 `Base` 定义。在 `app/main.py` 中显式导入所有模型以确保它们被注册

### 6. `app/main.py` - 确保所有模型被导入
**修复**: 在创建数据库表之前显式导入所有模型，确保它们被注册到 `Base.metadata`

## 验证方法

运行以下命令验证修复：

```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 check_imports.py
```

如果所有模块导入成功，应该看到 "✅ 所有模块导入成功！"

## 启动后端

修复后，可以使用以下命令启动：

```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

或者使用启动脚本：

```bash
cd /Users/yue/CursorTest/DataDest
./start_backend.sh
```

## 常见问题

### 如果遇到 "xcrun: error" 
这是 macOS 开发工具的问题，不影响代码本身。可以尝试：
```bash
xcode-select --install
```

### 如果遇到模块导入错误
确保在项目根目录下运行，并且 Python 路径正确：
```bash
cd /Users/yue/CursorTest/DataDest/backend
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
python3 -m uvicorn app.main:app --reload
```

