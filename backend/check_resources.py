#!/usr/bin/env python3
"""
检查后端服务启动所需的资源
"""
import sys
import os
import subprocess
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("1. 检查Python版本...")
    try:
        version = sys.version_info
        if version.major >= 3 and version.minor >= 9:
            print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} (符合要求 >= 3.9)")
            return True
        else:
            print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} (需要 >= 3.9)")
            return False
    except Exception as e:
        print(f"   ❌ 检查失败: {e}")
        return False

def check_dependencies():
    """检查依赖包"""
    print("\n2. 检查依赖包...")
    required_packages = [
        'fastapi',
        'uvicorn',
        'sqlalchemy',
        'pydantic',
        'pydantic_settings',
        'jose',
        'passlib',
        'cryptography',
        'psutil',
        'aiofiles'
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == 'pydantic_settings':
                __import__('pydantic_settings')
            elif package == 'jose':
                __import__('jose')
            else:
                __import__(package)
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package} (未安装)")
            missing.append(package)
    
    if missing:
        print(f"\n   缺少以下包: {', '.join(missing)}")
        print("   请运行: pip install -r requirements.txt")
        return False
    return True

def check_project_structure():
    """检查项目结构"""
    print("\n3. 检查项目结构...")
    base_path = Path(__file__).parent
    required_files = [
        'app/main.py',
        'app/core/config.py',
        'app/core/database.py',
        'app/core/security.py',
        'app/models/__init__.py',
        'app/models/user.py',
        'app/models/task.py',
        'app/api/auth.py',
        'app/api/tasks.py',
        'requirements.txt'
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = base_path / file_path
        if full_path.exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} (不存在)")
            all_exist = False
    
    return all_exist

def check_database():
    """检查数据库"""
    print("\n4. 检查数据库...")
    base_path = Path(__file__).parent
    db_file = base_path / 'datadest.db'
    
    if db_file.exists():
        size = db_file.stat().st_size
        print(f"   ✅ 数据库文件存在 (大小: {size} 字节)")
        
        # 检查是否有用户
        try:
            sys.path.insert(0, str(base_path))
            from app.core.database import SessionLocal
            from app.models.user import User
            
            db = SessionLocal()
            try:
                user_count = db.query(User).count()
                print(f"   ✅ 数据库中有 {user_count} 个用户")
                if user_count == 0:
                    print("   ⚠️  警告: 数据库中没有用户，请运行: python3 -m app.utils.init_db")
            finally:
                db.close()
        except Exception as e:
            print(f"   ⚠️  无法检查数据库内容: {e}")
        
        return True
    else:
        print("   ⚠️  数据库文件不存在（首次运行会自动创建）")
        return True  # 这不是错误，首次运行会创建

def check_config():
    """检查配置"""
    print("\n5. 检查配置...")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from app.core.config import settings
        
        print(f"   ✅ 配置加载成功")
        print(f"   - 数据库URL: {settings.DATABASE_URL}")
        print(f"   - 调试模式: {settings.DEBUG}")
        print(f"   - CORS来源: {settings.CORS_ORIGINS}")
        return True
    except Exception as e:
        print(f"   ❌ 配置加载失败: {e}")
        return False

def check_imports():
    """检查关键模块导入"""
    print("\n6. 检查模块导入...")
    base_path = Path(__file__).parent
    sys.path.insert(0, str(base_path))
    
    modules_to_check = [
        ('app.core.config', '配置模块'),
        ('app.core.database', '数据库模块'),
        ('app.core.security', '安全模块'),
        ('app.models', '模型模块'),
        ('app.api.auth', '认证API'),
        ('app.main', '主应用')
    ]
    
    all_ok = True
    for module_name, description in modules_to_check:
        try:
            __import__(module_name)
            print(f"   ✅ {description}")
        except Exception as e:
            print(f"   ❌ {description}: {e}")
            all_ok = False
    
    return all_ok

def check_port():
    """检查端口是否被占用"""
    print("\n7. 检查端口...")
    import socket
    
    port = 8000
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    
    if result == 0:
        print(f"   ⚠️  端口 {port} 已被占用")
        return False
    else:
        print(f"   ✅ 端口 {port} 可用")
        return True

def main():
    """主检查函数"""
    print("=" * 60)
    print("后端服务资源检查")
    print("=" * 60)
    
    results = []
    results.append(("Python版本", check_python_version()))
    results.append(("依赖包", check_dependencies()))
    results.append(("项目结构", check_project_structure()))
    results.append(("数据库", check_database()))
    results.append(("配置", check_config()))
    results.append(("模块导入", check_imports()))
    results.append(("端口", check_port()))
    
    print("\n" + "=" * 60)
    print("检查结果汇总")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name:15} {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有检查通过！可以启动后端服务")
        print("\n启动命令:")
        print("  cd /Users/yue/工作/日常交流/CursorTest/DataDest/backend")
        print("  python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
    else:
        print("❌ 部分检查未通过，请修复后重试")
    print("=" * 60)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())




