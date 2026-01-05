# 依赖包安装指南

## 问题
报错：`ModuleNotFoundError: No module named 'sqlalchemy'`

## 原因
依赖包未安装或未在虚拟环境中安装。

## 解决方案

### 方式1: 使用安装脚本（推荐）
```bash
cd /Users/yue/CursorTest/DataDest/backend
./install_dependencies.sh
```

### 方式2: 手动安装

#### 步骤1: 进入后端目录
```bash
cd /Users/yue/CursorTest/DataDest/backend
```

#### 步骤2: 创建并激活虚拟环境
```bash
# 创建虚拟环境（如果不存在）
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

#### 步骤3: 安装依赖
```bash
# 升级 pip
python3 -m pip install --upgrade pip

# 安装依赖包
python3 -m pip install -r requirements.txt
```

如果安装失败，可以使用国内镜像源：
```bash
python3 -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方式3: 使用启动脚本（会自动安装）
```bash
cd /Users/yue/CursorTest/DataDest
./start_backend.sh
```

启动脚本会自动：
1. 创建虚拟环境（如果不存在）
2. 激活虚拟环境
3. 安装依赖包
4. 初始化数据库
5. 启动服务

## 验证安装

安装完成后，验证关键依赖：

```bash
cd /Users/yue/CursorTest/DataDest/backend
source venv/bin/activate

# 验证 SQLAlchemy
python3 -c "import sqlalchemy; print('SQLAlchemy:', sqlalchemy.__version__)"

# 验证 FastAPI
python3 -c "import fastapi; print('FastAPI:', fastapi.__version__)"

# 验证 Uvicorn
python3 -c "import uvicorn; print('Uvicorn:', uvicorn.__version__)"
```

## 常见问题

### Q: 安装速度慢
A: 使用国内镜像源：
```bash
python3 -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: 权限错误
A: 确保在虚拟环境中安装，不要使用 `sudo`：
```bash
source venv/bin/activate
python3 -m pip install -r requirements.txt
```

### Q: 某些包安装失败
A: 
1. 确保 Python 版本 >= 3.9
2. 升级 pip: `python3 -m pip install --upgrade pip`
3. 单独安装失败的包: `python3 -m pip install 包名`

### Q: 虚拟环境激活失败
A: 
1. 检查虚拟环境是否存在: `ls -la venv/`
2. 重新创建虚拟环境: `rm -rf venv && python3 -m venv venv`

## 依赖包列表

主要依赖包：
- fastapi==0.104.1 - Web 框架
- uvicorn[standard]==0.24.0 - ASGI 服务器
- sqlalchemy==2.0.23 - ORM 框架
- pydantic==2.5.0 - 数据验证
- python-jose[cryptography]==3.3.0 - JWT 认证
- passlib[bcrypt]==1.7.4 - 密码哈希
- cryptography==41.0.7 - 加密库

完整列表见 `requirements.txt`


