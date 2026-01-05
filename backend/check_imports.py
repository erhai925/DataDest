#!/usr/bin/env python3
"""
检查所有导入是否正确
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(__file__))

def check_import(module_name, description):
    """检查单个模块导入"""
    try:
        __import__(module_name)
        print(f"✅ {description}: {module_name}")
        return True
    except Exception as e:
        print(f"❌ {description}: {module_name}")
        print(f"   错误: {str(e)}")
        return False

print("检查模块导入...\n")

errors = []

# 检查核心模块
if not check_import("app.core.config", "配置模块"):
    errors.append("app.core.config")
if not check_import("app.core.database", "数据库模块"):
    errors.append("app.core.database")
if not check_import("app.core.security", "安全模块"):
    errors.append("app.core.security")

# 检查模型
if not check_import("app.models", "模型基础"):
    errors.append("app.models")
if not check_import("app.models.user", "用户模型"):
    errors.append("app.models.user")
if not check_import("app.models.task", "任务模型"):
    errors.append("app.models.task")
if not check_import("app.models.certificate", "凭证模型"):
    errors.append("app.models.certificate")
if not check_import("app.models.policy", "策略模型"):
    errors.append("app.models.policy")
if not check_import("app.models.audit_log", "审计日志模型"):
    errors.append("app.models.audit_log")

# 检查核心功能
if not check_import("app.core.destruction_engine", "销毁引擎"):
    errors.append("app.core.destruction_engine")
if not check_import("app.core.certificate_system", "凭证系统"):
    errors.append("app.core.certificate_system")
if not check_import("app.core.policy_engine", "策略引擎"):
    errors.append("app.core.policy_engine")

# 检查API
if not check_import("app.api.auth", "认证API"):
    errors.append("app.api.auth")
if not check_import("app.api.tasks", "任务API"):
    errors.append("app.api.tasks")
if not check_import("app.api.certificates", "凭证API"):
    errors.append("app.api.certificates")
if not check_import("app.api.policies", "策略API"):
    errors.append("app.api.policies")
if not check_import("app.api.audit", "审计API"):
    errors.append("app.api.audit")
if not check_import("app.api.compliance", "合规API"):
    errors.append("app.api.compliance")

# 检查主应用
if not check_import("app.main", "主应用"):
    errors.append("app.main")

print("\n" + "="*50)
if errors:
    print(f"❌ 发现 {len(errors)} 个导入错误")
    sys.exit(1)
else:
    print("✅ 所有模块导入成功！")
    sys.exit(0)




