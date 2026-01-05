# 后端服务启动指南

## 问题解决

### 1. xcrun 错误
这是 macOS 开发工具的问题，通常不影响 Python 运行。如果确实需要修复：
```bash
xcode-select --install
```

### 2. 虚拟环境问题
启动脚本已修复，会自动创建虚拟环境。

### 3. 命令找不到
脚本已更新为使用 `python3` 和 `python3 -m pip`，确保使用正确的 Python 版本。

## 启动方式

### 方式1: 使用根目录启动脚本（推荐）
```bash
cd /Users/yue/CursorTest/DataDest
./start_backend.sh
```

### 方式2: 在后端目录内启动
```bash
cd /Users/yue/CursorTest/DataDest/backend
./start.sh
```

### 方式3: 手动启动
```bash
cd /Users/yue/CursorTest/DataDest/backend

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库（首次运行）
python3 -m app.utils.init_db

# 启动服务
python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 验证启动

启动成功后，访问：
- 服务地址: http://localhost:8000
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/api/health

## 常见问题

### Q: 虚拟环境创建失败
A: 确保 Python 3.9+ 已安装，运行 `python3 --version` 检查

### Q: 依赖安装失败
A: 
1. 升级 pip: `python3 -m pip install --upgrade pip`
2. 使用国内镜像: `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

### Q: 端口被占用
A: 修改启动命令中的端口号，或终止占用端口的进程

### Q: 数据库初始化失败
A: 检查文件权限，确保有写入权限




