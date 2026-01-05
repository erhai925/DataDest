#!/bin/bash
# 安装依赖包脚本

cd "$(dirname "$0")"

echo "检查 Python 环境..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    exit 1
fi

echo "Python 版本: $(python3 --version 2>&1 | head -1)"
echo ""

# 检查是否在虚拟环境中
if [ -z "$VIRTUAL_ENV" ]; then
    echo "未在虚拟环境中，检查是否需要创建..."
    
    if [ ! -d "venv" ]; then
        echo "创建虚拟环境..."
        python3 -m venv venv 2>&1 | grep -v "xcrun" || true
        
        if [ ! -d "venv" ] || [ ! -f "venv/bin/activate" ]; then
            echo "警告: 虚拟环境创建可能失败，尝试直接安装到系统 Python"
        else
            echo "激活虚拟环境..."
            source venv/bin/activate
        fi
    else
        echo "激活现有虚拟环境..."
        source venv/bin/activate
    fi
else
    echo "已在虚拟环境中: $VIRTUAL_ENV"
fi

echo ""
echo "升级 pip..."
python3 -m pip install --upgrade pip --quiet

echo ""
echo "安装依赖包..."
echo "这可能需要几分钟时间..."
echo ""

# 跳过代理，使用国内镜像源
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true

# 尝试使用清华大学镜像源安装
echo "使用清华大学镜像源..."
if python3 -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn; then
    echo ""
    echo "✅ 依赖包安装成功！"
else
    echo ""
    echo "使用阿里云镜像源重试..."
    if python3 -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com; then
        echo ""
        echo "✅ 依赖包安装成功（使用阿里云镜像）！"
    else
        echo ""
        echo "使用默认源（无代理）重试..."
        unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
        if python3 -m pip install -r requirements.txt --no-proxy; then
            echo ""
            echo "✅ 依赖包安装成功！"
        else
            echo ""
            echo "❌ 依赖包安装失败"
            echo ""
            echo "请检查网络连接或手动安装:"
            echo "  unset http_proxy https_proxy"
            echo "  python3 -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple"
            exit 1
        fi
    fi
fi

echo ""
echo "验证安装..."
python3 -c "import sqlalchemy; print('✅ SQLAlchemy:', sqlalchemy.__version__)" 2>&1 | grep -v "xcrun" || echo "❌ SQLAlchemy 未正确安装"
python3 -c "import fastapi; print('✅ FastAPI:', fastapi.__version__)" 2>&1 | grep -v "xcrun" || echo "❌ FastAPI 未正确安装"
python3 -c "import uvicorn; print('✅ Uvicorn:', uvicorn.__version__)" 2>&1 | grep -v "xcrun" || echo "❌ Uvicorn 未正确安装"

echo ""
echo "安装完成！"

