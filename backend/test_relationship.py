#!/usr/bin/env python3
"""
测试关系定义是否正确
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

def test_relationships():
    """测试关系定义"""
    try:
        print("导入模型...")
        from app.models.user import User
        from app.models.task import DestructionTask
        print("✅ 模型导入成功")
        
        print("\n检查 User 模型的关系属性...")
        print(f"  created_tasks: {hasattr(User, 'created_tasks')}")
        print(f"  approved_tasks: {hasattr(User, 'approved_tasks')}")
        
        print("\n检查 DestructionTask 模型的关系属性...")
        print(f"  creator: {hasattr(DestructionTask, 'creator')}")
        print(f"  approver: {hasattr(DestructionTask, 'approver')}")
        
        print("\n检查关系配置...")
        from sqlalchemy.orm import configure_mappers
        configure_mappers()
        print("✅ 关系配置成功")
        
        print("\n检查 User.created_tasks 关系...")
        rel = User.created_tasks.property
        print(f"  关系类型: {type(rel)}")
        print(f"  目标类: {rel.mapper.class_.__name__}")
        
        print("\n✅ 所有关系测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_relationships()
    sys.exit(0 if success else 1)


