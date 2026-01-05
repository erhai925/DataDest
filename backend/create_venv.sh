#!/bin/bash
# 创建虚拟环境的辅助脚本

cd "$(dirname "$0")"

echo "尝试创建虚拟环境..."

# 方法1: 使用默认 python3
echo "方法1: 使用 python3..."
python3 -m venv venv 2>&1 | grep -v "xcrun" || true

if [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
    echo "✅ 虚拟环境创建成功（方法1）"
    exit 0
fi

# 方法2: 使用 /usr/bin/python3
echo "方法2: 使用 /usr/bin/python3..."
if [ -f "/usr/bin/python3" ]; then
    /usr/bin/python3 -m venv venv 2>&1 | grep -v "xcrun" || true
    
    if [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
        echo "✅ 虚拟环境创建成功（方法2）"
        exit 0
    fi
fi

# 方法3: 使用 python（如果存在）
echo "方法3: 使用 python..."
if command -v python &> /dev/null; then
    python -m venv venv 2>&1 | grep -v "xcrun" || true
    
    if [ -d "venv" ] && [ -f "venv/bin/activate" ]; then
        echo "✅ 虚拟环境创建成功（方法3）"
        exit 0
    fi
fi

echo "❌ 所有方法都失败了"
echo ""
echo "请尝试以下解决方案:"
echo "1. 安装 Command Line Tools:"
echo "   xcode-select --install"
echo ""
echo "2. 重置开发工具路径:"
echo "   sudo xcode-select --reset"
echo ""
echo "3. 手动安装 Python 3.9+:"
echo "   brew install python3"
echo ""
exit 1




