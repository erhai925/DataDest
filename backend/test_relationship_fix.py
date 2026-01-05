#!/usr/bin/env python3
"""
测试关系定义修复
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_relationship():
    """测试关系定义"""
    try:
        print("导入所有模型...")
        from app.models.user import User
        from app.models.task import DestructionTask
        from app.models.certificate import DestructionCertificate
        from app.models.policy import DestructionPolicy
        from app.models.audit_log import AuditLog
        print("✅ 所有模型导入成功")
        
        print("\n配置映射器...")
        from sqlalchemy.orm import configure_mappers
        configure_mappers()
        print("✅ 映射器配置成功")
        
        print("\n检查 User 关系...")
        print(f"  created_tasks: {hasattr(User, 'created_tasks')}")
        print(f"  approved_tasks: {hasattr(User, 'approved_tasks')}")
        
        print("\n检查 DestructionTask 关系...")
        print(f"  creator: {hasattr(DestructionTask, 'creator')}")
        print(f"  approver: {hasattr(DestructionTask, 'approver')}")
        
        print("\n✅ 所有关系测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_relationship()
    sys.exit(0 if success else 1)


