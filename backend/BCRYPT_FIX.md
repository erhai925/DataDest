# bcrypt 版本兼容性问题修复

## 问题描述

错误信息：
```
AttributeError: module 'bcrypt' has no attribute '__about__'
password cannot be longer than 72 bytes
```

**原因**：bcrypt 5.0.0 版本与 passlib 1.7.4 不兼容。bcrypt 5.0.0 移除了 `__about__` 属性，导致 passlib 无法读取版本信息。

## 快速修复（推荐）

### 方式1: 使用快速修复脚本
```bash
cd /Users/yue/CursorTest/DataDest/backend
./quick_fix_bcrypt.sh
```

### 方式2: 手动修复
```bash
cd /Users/yue/CursorTest/DataDest/backend

# 激活虚拟环境
source venv/bin/activate

# 卸载当前版本
pip uninstall -y bcrypt

# 安装兼容版本
pip install "bcrypt==4.1.2" --no-cache-dir --force-reinstall
```

### 方式3: 使用修复脚本
```bash
cd /Users/yue/CursorTest/DataDest/backend
./fix_bcrypt.sh
```

## 验证修复

修复后，验证 bcrypt 是否正常工作：

```bash
cd /Users/yue/CursorTest/DataDest/backend
source venv/bin/activate

python3 -c "
from app.core.security import get_password_hash, verify_password
hash = get_password_hash('admin123')
print('✅ 密码哈希生成成功')
result = verify_password('admin123', hash)
print(f'✅ 密码验证: {result}')
"
```

然后重新运行数据库初始化：

```bash
python3 -m app.utils.init_db
```

## 兼容版本

- **推荐**: bcrypt==4.1.2（与 passlib 1.7.4 完全兼容）
- **备选**: bcrypt==4.0.1（如果 4.1.2 安装失败）

## 已修复的文件

- `backend/requirements.txt` - 指定 bcrypt==4.1.2
- `backend/app/core/security.py` - 添加了密码长度处理
- `backend/start_backend.sh` - 自动修复 bcrypt 版本
- `backend/fix_bcrypt.sh` - 修复脚本
- `backend/quick_fix_bcrypt.sh` - 快速修复脚本

## 注意事项

- 如果已经安装了 bcrypt 5.0.0，必须先卸载再安装 4.1.2
- 使用 `--force-reinstall` 确保完全替换
- 使用 `--no-cache-dir` 避免使用缓存的错误版本
