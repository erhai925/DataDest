#!/usr/bin/env python3
"""
测试模型导入和关系定义
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_models():
    """测试所有模型能否正确导入和初始化"""
    try:
        print("1. 导入 Base...")
        from app.models import Base
        print("   ✅ Base 导入成功")
        
        print("\n2. 导入所有模型...")
        from app.models.user import User
        print("   ✅ User 模型导入成功")
        
        from app.models.task import DestructionTask
        print("   ✅ DestructionTask 模型导入成功")
        
        from app.models.certificate import DestructionCertificate
        print("   ✅ DestructionCertificate 模型导入成功")
        
        from app.models.policy import DestructionPolicy
        print("   ✅ DestructionPolicy 模型导入成功")
        
        from app.models.audit_log import AuditLog
        print("   ✅ AuditLog 模型导入成功")
        
        print("\n3. 检查关系定义...")
        # 检查 User 模型的关系
        if hasattr(User, 'created_tasks'):
            print("   ✅ User.created_tasks 关系存在")
        else:
            print("   ❌ User.created_tasks 关系不存在")
            return False
        
        if hasattr(User, 'approved_tasks'):
            print("   ✅ User.approved_tasks 关系存在")
        else:
            print("   ❌ User.approved_tasks 关系不存在")
            return False
        
        # 检查 DestructionTask 模型的关系
        if hasattr(DestructionTask, 'creator'):
            print("   ✅ DestructionTask.creator 关系存在")
        else:
            print("   ❌ DestructionTask.creator 关系不存在")
            return False
        
        if hasattr(DestructionTask, 'approver'):
            print("   ✅ DestructionTask.approver 关系存在")
        else:
            print("   ❌ DestructionTask.approver 关系不存在")
            return False
        
        print("\n4. 测试模型初始化...")
        # 尝试创建表结构（不实际创建，只验证定义）
        try:
            # 这会触发所有关系的解析
            metadata = Base.metadata
            print("   ✅ 元数据初始化成功")
            print(f"   - 表数量: {len(metadata.tables)}")
        except Exception as e:
            print(f"   ❌ 元数据初始化失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("\n✅ 所有模型测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_models()
    sys.exit(0 if success else 1)



