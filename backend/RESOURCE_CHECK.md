# 后端服务资源检查清单

## 必需资源检查

### 1. Python 环境
- **要求**: Python 3.9 或更高版本
- **检查命令**: `python3 --version`
- **位置**: `/usr/bin/python3`

### 2. 依赖包
所有依赖包在 `requirements.txt` 中定义，包括：
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- sqlalchemy==2.0.23
- pydantic==2.5.0
- pydantic-settings==2.1.0
- python-jose[cryptography]==3.3.0
- passlib[bcrypt]==1.7.4
- python-multipart==0.0.6
- celery==5.3.4
- redis==5.0.1
- cryptography==41.0.7
- pycryptodome==3.19.0
- psutil==5.9.6
- aiofiles==23.2.1
- python-dateutil==2.8.2

**安装命令**:
```bash
cd /Users/yue/CursorTest/DataDest/backend
pip install -r requirements.txt
```

### 3. 项目结构
必需的文件和目录：
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              ✅ 主应用入口
│   ├── api/                 ✅ API路由
│   │   ├── auth.py
│   │   ├── tasks.py
│   │   ├── certificates.py
│   │   ├── policies.py
│   │   ├── audit.py
│   │   └── compliance.py
│   ├── core/                ✅ 核心功能
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── security.py
│   │   ├── destruction_engine.py
│   │   ├── certificate_system.py
│   │   ├── policy_engine.py
│   │   ├── dependencies.py
│   │   └── compliance_standards.py
│   ├── models/              ✅ 数据模型
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── task.py
│   │   ├── certificate.py
│   │   ├── policy.py
│   │   └── audit_log.py
│   ├── schemas/             ✅ Pydantic模式
│   │   ├── user.py
│   │   ├── task.py
│   │   ├── certificate.py
│   │   ├── policy.py
│   │   └── audit.py
│   ├── services/            ✅ 业务服务
│   │   └── audit_service.py
│   └── utils/               ✅ 工具函数
│       └── init_db.py
├── requirements.txt         ✅ 依赖列表
└── check_resources.py       ✅ 资源检查脚本
```

### 4. 数据库
- **类型**: SQLite（开发环境）
- **文件**: `backend/datadest.db`
- **首次运行**: 会自动创建
- **初始化用户**: 运行 `python3 -m app.utils.init_db`

### 5. 配置文件
- **位置**: `app/core/config.py`
- **环境变量**: 支持 `.env` 文件（可选）
- **默认配置**:
  - 数据库: `sqlite:///./datadest.db`
  - 端口: 8000
  - CORS: `["http://localhost:3000", "http://localhost:5173"]`

### 6. 端口
- **默认端口**: 8000
- **检查命令**: `lsof -i :8000` 或 `netstat -an | grep 8000`

## 快速检查脚本

运行资源检查脚本：
```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 check_resources.py
```

## 常见问题

### Q: 依赖包安装失败
A: 
1. 确保使用 Python 3.9+
2. 使用虚拟环境: `python3 -m venv venv && source venv/bin/activate`
3. 升级 pip: `pip install --upgrade pip`
4. 单独安装失败的包

### Q: 模块导入错误
A:
1. 确保在 `backend` 目录下运行
2. 检查 `PYTHONPATH` 环境变量
3. 运行 `python3 check_imports.py` 检查导入

### Q: 数据库错误
A:
1. 检查数据库文件权限
2. 确保 SQLite 可用
3. 运行初始化脚本: `python3 -m app.utils.init_db`

### Q: 端口被占用
A:
1. 查找占用进程: `lsof -i :8000`
2. 终止进程或更改端口
3. 修改启动命令中的端口号

## 启动前检查清单

- [ ] Python 3.9+ 已安装
- [ ] 所有依赖包已安装
- [ ] 项目结构完整
- [ ] 数据库已初始化（可选，首次运行会自动创建）
- [ ] 端口 8000 可用
- [ ] 配置文件正确

## 启动命令

### 方式1: 使用启动脚本
```bash
cd /Users/yue/CursorTest/DataDest
./start_backend.sh
```

### 方式2: 手动启动
```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 方式3: 使用虚拟环境
```bash
cd /Users/yue/CursorTest/DataDest/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```




