"""
销毁策略模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models import Base
from app.models.task import DataSensitivity, DestructionMethod


class PolicyStatus(str, enum.Enum):
    """策略状态"""
    ACTIVE = "active"  # 激活
    INACTIVE = "inactive"  # 未激活


class DestructionPolicy(Base):
    """销毁策略表"""
    __tablename__ = "destruction_policies"
    
    id = Column(Integer, primary_key=True, index=True)
    policy_name = Column(String(200), nullable=False)  # 策略名称
    description = Column(Text)  # 策略描述
    
    # 匹配条件
    data_sensitivity = Column(Enum(DataSensitivity))  # 数据敏感级别（None表示匹配所有）
    department = Column(String(100))  # 部门（None表示匹配所有）
    project = Column(String(100))  # 项目（None表示匹配所有）
    data_tags = Column(JSON)  # 数据标签（列表，空表示匹配所有）
    data_types = Column(JSON)  # 数据类型列表（空表示匹配所有）
    
    # 销毁方法配置
    destruction_method = Column(Enum(DestructionMethod), nullable=False)  # 销毁方法
    overwrite_rounds = Column(Integer, default=1)  # 覆写轮数
    standard_compliance = Column(String(100))  # 合规标准
    
    # 其他配置
    require_approval = Column(Boolean, default=True)  # 是否需要审批
    approval_roles = Column(JSON)  # 可审批的角色列表
    verify_after_destruction = Column(Boolean, default=True)  # 销毁后是否验证
    
    # 状态
    status = Column(Enum(PolicyStatus), default=PolicyStatus.ACTIVE, nullable=False)
    priority = Column(Integer, default=0)  # 优先级（数字越大优先级越高）
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))
    
    # 关系
    tasks = relationship("DestructionTask", back_populates="policy")


