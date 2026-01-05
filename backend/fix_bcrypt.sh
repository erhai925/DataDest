#!/bin/bash
# 修复 bcrypt 版本兼容性问题

cd "$(dirname "$0")"

echo "修复 bcrypt 版本兼容性问题..."
echo ""

# 激活虚拟环境（如果存在）
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "卸载旧版本的 bcrypt..."
python3 -m pip uninstall -y bcrypt 2>/dev/null || true

echo "安装兼容版本的 bcrypt (4.1.2)..."
python3 -m pip install "bcrypt==4.1.2" --no-cache-dir --force-reinstall || {
    echo "使用默认源安装失败，尝试使用镜像源..."
    python3 -m pip install "bcrypt==4.1.2" -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir --force-reinstall || {
        echo "安装失败，尝试安装 4.0.1 版本..."
        python3 -m pip install "bcrypt==4.0.1" --no-cache-dir --force-reinstall || {
            echo "❌ 所有安装尝试都失败"
            exit 1
        }
    }
}

echo ""
echo "验证安装..."
python3 -c "
try:
    import bcrypt
    print(f'✅ bcrypt 版本: {bcrypt.__version__ if hasattr(bcrypt, \"__version__\") else \"未知\"}')
except Exception as e:
    print(f'❌ bcrypt 导入失败: {e}')

try:
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
    test_hash = pwd_context.hash('test123')
    print('✅ passlib 与 bcrypt 兼容')
except Exception as e:
    print(f'❌ passlib 测试失败: {e}')
"

echo ""
echo "修复完成！"

