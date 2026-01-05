#!/bin/bash
# 后端启动脚本

# 获取脚本所在目录（处理路径中的空格和特殊字符）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="${SCRIPT_DIR}/backend"

# 显示路径信息（用于调试）
echo "项目目录: $SCRIPT_DIR"
echo "后端目录: $BACKEND_DIR"

# 进入后端目录
if [ ! -d "$BACKEND_DIR" ]; then
    echo "错误: 后端目录不存在: $BACKEND_DIR"
    exit 1
fi

cd "$BACKEND_DIR" || {
    echo "错误: 无法进入后端目录: $BACKEND_DIR"
    exit 1
}

echo "当前工作目录: $(pwd)"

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
        echo "错误: 创建虚拟环境失败"
        echo ""
        echo "可能的解决方案:"
        echo "1. 安装 Command Line Tools: xcode-select --install"
        echo "2. 重置开发工具路径: sudo xcode-select --reset"
        echo "3. 使用系统 Python（如果已安装）"
        echo ""
        echo "尝试使用系统 Python 创建虚拟环境..."
        
        # 尝试使用 /usr/bin/python3
        if [ -f "/usr/bin/python3" ]; then
            echo "使用 /usr/bin/python3 创建虚拟环境..."
            /usr/bin/python3 -m venv venv 2>&1 | grep -v "xcrun" || true
            
            if [ ! -d "venv" ] || [ ! -f "venv/bin/activate" ]; then
                echo "错误: 仍然无法创建虚拟环境"
                echo "请手动安装 Command Line Tools 或使用其他 Python 版本"
                exit 1
            fi
        else
            exit 1
        fi
    fi
    echo "虚拟环境创建成功"
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate || {
    echo "错误: 激活虚拟环境失败"
    exit 1
}

# 升级 pip
echo "升级 pip..."
python3 -m pip install --upgrade pip --quiet || {
    echo "警告: pip 升级失败，继续安装依赖"
}

# 安装依赖
echo "安装依赖包..."
echo "这可能需要几分钟时间，请耐心等待..."

# 先卸载可能不兼容的 bcrypt 版本
echo "检查并修复 bcrypt 版本兼容性..."
python3 -m pip uninstall -y bcrypt 2>/dev/null || true

# 安装依赖（跳过代理，使用国内镜像源）
echo "使用清华大学镜像源安装依赖包..."
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
python3 -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn || {
    echo ""
    echo "使用阿里云镜像源重试..."
    python3 -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com || {
        echo ""
        echo "使用默认源（无代理）重试..."
        unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
        python3 -m pip install -r requirements.txt --no-proxy || {
            echo "错误: 安装依赖包失败"
            echo ""
            echo "请手动运行:"
            echo "  cd \"$BACKEND_DIR\""
            echo "  ./install_dependencies.sh"
            exit 1
        }
    }
}

# 确保 bcrypt 版本正确（修复兼容性问题）
echo "修复 bcrypt 版本兼容性..."
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
python3 -m pip uninstall -y bcrypt 2>/dev/null || true
python3 -m pip install "bcrypt==4.1.2" --no-cache-dir --force-reinstall -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn 2>&1 | grep -v "xcrun" || {
    echo "尝试安装 bcrypt 4.0.1..."
    python3 -m pip install "bcrypt==4.0.1" --no-cache-dir --force-reinstall -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn 2>&1 | grep -v "xcrun" || true
}

# 验证 bcrypt 兼容性
echo "验证 bcrypt 兼容性..."
python3 -c "
try:
    from passlib.context import CryptContext
    ctx = CryptContext(schemes=['bcrypt'], deprecated='auto')
    test_hash = ctx.hash('test')
    print('✅ bcrypt 兼容性验证通过')
except Exception as e:
    print(f'⚠️  bcrypt 兼容性警告: {e}')
" 2>&1 | grep -v "xcrun" || true

# 验证关键依赖
echo "验证关键依赖..."
python3 -c "import sqlalchemy; print('✅ SQLAlchemy:', sqlalchemy.__version__)" 2>&1 | grep -v "xcrun" || {
    echo "❌ SQLAlchemy 未正确安装"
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


