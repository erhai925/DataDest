"""
用户模型
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models import Base


class UserRole(str, enum.Enum):
    """用户角色"""
    ADMIN = "admin"  # 管理员
    AUDITOR = "auditor"  # 审计员
    APPROVER = "approver"  # 审批员
    OPERATOR = "operator"  # 操作员
    USER = "user"  # 普通用户


class User(Base):
    """用户表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    department = Column(String(100))  # 部门
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系 - 由于 DestructionTask 有多个指向 User 的外键（creator_id, approver_id, executor_id）
    # 需要明确指定 foreign_keys 来区分不同的关系
    # 使用字符串形式避免循环导入，SQLAlchemy 会在所有模型加载后解析
    created_tasks = relationship(
        "DestructionTask", 
        back_populates="creator",
        foreign_keys="DestructionTask.creator_id"
    )
    approved_tasks = relationship(
        "DestructionTask", 
        back_populates="approver",
        foreign_keys="DestructionTask.approver_id"
    )



