#!/bin/bash
# 快速修复 bcrypt 版本问题

cd "$(dirname "$0")"

echo "快速修复 bcrypt 版本兼容性问题..."
echo ""

# 激活虚拟环境（如果存在）
if [ -d "venv" ]; then
    echo "激活虚拟环境..."
    source venv/bin/activate
fi

echo "步骤 1: 卸载当前 bcrypt..."
python3 -m pip uninstall -y bcrypt 2>/dev/null || true

echo "步骤 2: 安装兼容版本 bcrypt 4.1.2..."
# 跳过代理，使用国内镜像源
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY 2>/dev/null || true
python3 -m pip install "bcrypt==4.1.2" --no-cache-dir --force-reinstall -i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn || {
    echo "使用阿里云镜像源重试..."
    python3 -m pip install "bcrypt==4.1.2" --no-cache-dir --force-reinstall -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
}

echo ""
echo "步骤 3: 验证安装..."
python3 << 'EOF'
try:
    import bcrypt
    # 测试 bcrypt 是否正常工作
    import passlib.context
    ctx = passlib.context.CryptContext(schemes=['bcrypt'], deprecated='auto')
    test_hash = ctx.hash('test123')
    result = ctx.verify('test123', test_hash)
    if result:
        print('✅ bcrypt 工作正常！')
    else:
        print('❌ bcrypt 验证失败')
except Exception as e:
    print(f'❌ 测试失败: {e}')
    import traceback
    traceback.print_exc()
EOF

echo ""
echo "修复完成！现在可以运行: python3 -m app.utils.init_db"

