"""
审计日志模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models import Base


class AuditAction(str, enum.Enum):
    """审计操作类型"""
    CREATE_TASK = "create_task"  # 创建任务
    APPROVE_TASK = "approve_task"  # 审批任务
    REJECT_TASK = "reject_task"  # 拒绝任务
    EXECUTE_TASK = "execute_task"  # 执行任务
    CANCEL_TASK = "cancel_task"  # 取消任务
    VIEW_CERTIFICATE = "view_certificate"  # 查看凭证
    CREATE_POLICY = "create_policy"  # 创建策略
    UPDATE_POLICY = "update_policy"  # 更新策略
    DELETE_POLICY = "delete_policy"  # 删除策略
    LOGIN = "login"  # 登录
    LOGOUT = "logout"  # 登出
    CREATE_USER = "create_user"  # 创建用户
    UPDATE_USER = "update_user"  # 更新用户
    DELETE_USER = "delete_user"  # 删除用户


class AuditLog(Base):
    """审计日志表"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 操作信息
    action = Column(Enum(AuditAction), nullable=False)  # 操作类型
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 操作用户
    username = Column(String(50), nullable=False)  # 用户名（冗余，便于查询）
    
    # 关联资源
    resource_type = Column(String(50))  # 资源类型（task, certificate, policy等）
    resource_id = Column(Integer)  # 资源ID
    
    # 操作详情
    description = Column(Text)  # 操作描述
    details = Column(JSON)  # 详细信息（JSON格式）
    
    # 请求信息
    ip_address = Column(String(50))  # IP地址
    user_agent = Column(String(500))  # User Agent
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # 关系
    user = relationship("User", foreign_keys=[user_id])





