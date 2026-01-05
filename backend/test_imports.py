#!/usr/bin/env python3
"""
测试所有模块导入是否正常
"""
import sys

def test_imports():
    """测试导入"""
    errors = []
    
    try:
        print("测试导入 app.core.config...")
        from app.core.config import settings
        print("✓ app.core.config")
    except Exception as e:
        errors.append(f"app.core.config: {e}")
    
    try:
        print("测试导入 app.core.database...")
        from app.core.database import engine, get_db
        print("✓ app.core.database")
    except Exception as e:
        errors.append(f"app.core.database: {e}")
    
    try:
        print("测试导入 app.models...")
        from app.models import Base
        from app.models.user import User
        from app.models.task import DestructionTask
        from app.models.certificate import DestructionCertificate
        from app.models.policy import DestructionPolicy
        from app.models.audit_log import AuditLog
        print("✓ app.models")
    except Exception as e:
        errors.append(f"app.models: {e}")
    
    try:
        print("测试导入 app.schemas...")
        from app.schemas import (
            User, UserCreate, DestructionTask, DestructionCertificate,
            DestructionPolicy, AuditLog
        )
        print("✓ app.schemas")
    except Exception as e:
        errors.append(f"app.schemas: {e}")
    
    try:
        print("测试导入 app.api...")
        from app.api import auth, tasks, certificates, policies, audit, compliance
        print("✓ app.api")
    except Exception as e:
        errors.append(f"app.api: {e}")
    
    try:
        print("测试导入 app.core.destruction_engine...")
        from app.core.destruction_engine import DestructionEngine
        print("✓ app.core.destruction_engine")
    except Exception as e:
        errors.append(f"app.core.destruction_engine: {e}")
    
    try:
        print("测试导入 app.core.certificate_system...")
        from app.core.certificate_system import CertificateSystem
        print("✓ app.core.certificate_system")
    except Exception as e:
        errors.append(f"app.core.certificate_system: {e}")
    
    try:
        print("测试导入 app.core.policy_engine...")
        from app.core.policy_engine import PolicyEngine
        print("✓ app.core.policy_engine")
    except Exception as e:
        errors.append(f"app.core.policy_engine: {e}")
    
    try:
        print("测试导入 app.main...")
        from app.main import app
        print("✓ app.main")
    except Exception as e:
        errors.append(f"app.main: {e}")
    
    if errors:
        print("\n❌ 发现以下错误:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ 所有模块导入成功！")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)




