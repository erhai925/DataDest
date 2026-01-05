#!/usr/bin/env python3
"""
测试登录功能
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.security import verify_password, get_password_hash
from app.models.user import User

def test_user_exists():
    """检查用户是否存在"""
    db: Session = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print(f"✅ 找到用户: {admin.username}")
            print(f"   邮箱: {admin.email}")
            print(f"   角色: {admin.role}")
            print(f"   是否激活: {admin.is_active}")
            print(f"   密码哈希: {admin.hashed_password[:50]}...")
            
            # 测试密码验证
            test_password = "admin123"
            is_valid = verify_password(test_password, admin.hashed_password)
            print(f"\n测试密码验证:")
            print(f"   密码: {test_password}")
            print(f"   验证结果: {'✅ 正确' if is_valid else '❌ 错误'}")
            
            return True
        else:
            print("❌ 未找到 admin 用户")
            print("   请运行: python3 -m app.utils.init_db")
            return False
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("检查登录用户...\n")
    success = test_user_exists()
    sys.exit(0 if success else 1)




