"""
销毁策略引擎 - 自动匹配销毁策略
"""
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.models.policy import DestructionPolicy, PolicyStatus
from app.models.task import DataSensitivity, DataType, DestructionMethod


class PolicyEngine:
    """销毁策略匹配引擎"""
    
    @staticmethod
    def match_policy(
        db: Session,
        data_sensitivity: DataSensitivity,
        data_type: DataType,
        department: Optional[str] = None,
        project: Optional[str] = None,
        data_tags: Optional[list] = None
    ) -> Optional[DestructionPolicy]:
        """
        根据条件自动匹配销毁策略
        
        Args:
            db: 数据库会话
            data_sensitivity: 数据敏感级别
            data_type: 数据类型
            department: 部门
            project: 项目
            data_tags: 数据标签
        
        Returns:
            匹配的策略，如果没有则返回None
        """
        # 查询所有激活的策略，按优先级排序
        policies = db.query(DestructionPolicy).filter(
            DestructionPolicy.status == PolicyStatus.ACTIVE
        ).order_by(DestructionPolicy.priority.desc()).all()
        
        for policy in policies:
            # 检查敏感级别匹配
            if policy.data_sensitivity and policy.data_sensitivity != data_sensitivity:
                continue
            
            # 检查数据类型匹配
            if policy.data_types and data_type.value not in policy.data_types:
                continue
            
            # 检查部门匹配
            if policy.department and policy.department != department:
                continue
            
            # 检查项目匹配
            if policy.project and policy.project != project:
                continue
            
            # 检查标签匹配
            if policy.data_tags and data_tags:
                if not any(tag in policy.data_tags for tag in data_tags):
                    continue
            
            # 匹配成功
            return policy
        
        return None
    
    @staticmethod
    def get_default_policy(
        data_sensitivity: DataSensitivity,
        data_type: DataType
    ) -> dict:
        """
        获取默认策略（当没有匹配的策略时使用）
        
        Returns:
            包含销毁方法和配置的字典
        """
        if data_sensitivity == DataSensitivity.NORMAL:
            return {
                "destruction_method": DestructionMethod.SINGLE_OVERWRITE,
                "overwrite_rounds": 1,
                "standard_compliance": None,
                "require_approval": False
            }
        elif data_sensitivity == DataSensitivity.SENSITIVE:
            return {
                "destruction_method": DestructionMethod.DOD_5220_22_M,
                "overwrite_rounds": 3,
                "standard_compliance": "DoD 5220.22-M",
                "require_approval": True
            }
        elif data_sensitivity == DataSensitivity.HIGHLY_SENSITIVE:
            if data_type in [DataType.SSD, DataType.CLOUD_STORAGE]:
                return {
                    "destruction_method": DestructionMethod.CRYPTO_ERASE,
                    "overwrite_rounds": 0,
                    "standard_compliance": "NIST SP 800-88",
                    "require_approval": True
                }
            return {
                "destruction_method": DestructionMethod.NIST_SP_800_88,
                "overwrite_rounds": 7,
                "standard_compliance": "NIST SP 800-88",
                "require_approval": True
            }
        
        return {
            "destruction_method": DestructionMethod.MULTI_OVERWRITE,
            "overwrite_rounds": 3,
            "standard_compliance": None,
            "require_approval": True
        }

