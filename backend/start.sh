#!/bin/bash
# 后端启动脚本（在后端目录内运行）

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.9+"
    exit 1
fi

echo "Python 版本: $(python3 --version 2>&1 | head -1)"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    # 忽略 xcrun 错误，只检查虚拟环境是否成功创建
    python3 -m venv venv 2>&1 | grep -v "xcrun" || true
    
    # 验证虚拟环境是否创建成功
    if [ ! -d "venv" ] || [ ! -f "venv/bin/activate" ]; then
        echo "警告: 使用 python3 创建失败，尝试其他方法..."
        
        # 尝试使用 /usr/bin/python3
        if [ -f "/usr/bin/python3" ]; then
            echo "尝试使用 /usr/bin/python3..."
            /usr/bin/python3 -m venv venv 2>&1 | grep -v "xcrun" || true
        fi
        
        # 再次验证
        if [ ! -d "venv" ] || [ ! -f "venv/bin/activate" ]; then
            echo "错误: 创建虚拟环境失败"
            echo ""
            echo "请尝试以下解决方案:"
            echo "1. 安装 Command Line Tools: xcode-select --install"
            echo "2. 重置开发工具路径: sudo xcode-select --reset"
            echo "3. 运行辅助脚本: ./create_venv.sh"
            exit 1
        fi
    fi
    echo "✅ 虚拟环境创建成功"
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate || {
    echo "错误: 激活虚拟环境失败"
    exit 1
}

# 升级 pip
echo "升级 pip..."
python3 -m pip install --upgrade pip --quiet

# 安装依赖
echo "安装依赖包..."
python3 -m pip install -r requirements.txt || {
    echo "错误: 安装依赖包失败"
    exit 1
}

# 初始化数据库（如果不存在）
if [ ! -f "datadest.db" ]; then
    echo "初始化数据库..."
    python3 -m app.utils.init_db || {
        echo "警告: 数据库初始化失败，但继续启动服务"
    }
fi

# 启动服务
echo "启动后端服务..."
echo "服务地址: http://localhost:8000"
echo "API文档: http://localhost:8000/docs"
echo "按 Ctrl+C 停止服务"
echo ""

python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

