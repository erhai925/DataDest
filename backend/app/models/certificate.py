"""
销毁凭证模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models import Base


class DestructionCertificate(Base):
    """销毁凭证表 - 不可篡改的销毁证明"""
    __tablename__ = "destruction_certificates"
    
    id = Column(Integer, primary_key=True, index=True)
    certificate_id = Column(String(100), unique=True, index=True, nullable=False)  # 凭证唯一ID
    
    # 关联任务
    task_id = Column(Integer, ForeignKey("destruction_tasks.id"), unique=True, nullable=False)
    
    # 销毁信息
    destruction_time = Column(DateTime, nullable=False)  # 销毁时间
    operator_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 操作人ID
    operator_name = Column(String(100), nullable=False)  # 操作人姓名
    device_id = Column(String(100))  # 设备ID
    data_type = Column(String(50), nullable=False)  # 数据类型
    
    # 销毁方式
    destruction_method = Column(String(100), nullable=False)  # 销毁方式
    standard_compliance = Column(String(100))  # 符合标准（如DoD 5220.22-M）
    overwrite_rounds = Column(Integer)  # 覆写轮数
    
    # 验证报告
    verification_passed = Column(Boolean, nullable=False)  # 验证是否通过
    verification_report = Column(JSON, nullable=False)  # 详细验证报告
    verification_details = Column(Text)  # 验证详情（如覆写后读取验证为全零/随机值）
    
    # 哈希链（不可篡改）
    previous_hash = Column(String(64))  # 上一个凭证的哈希值
    current_hash = Column(String(64), nullable=False, index=True)  # 当前凭证的哈希值
    merkle_root = Column(String(64))  # Merkle树根（用于批量验证）
    
    # 元数据
    extra_metadata = Column(JSON)  # 额外元数据（metadata 是 SQLAlchemy 保留字）
    is_valid = Column(Boolean, default=True)  # 凭证是否有效
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    task = relationship("DestructionTask", back_populates="certificate")
    operator = relationship("User", foreign_keys=[operator_id])




