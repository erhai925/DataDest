"""
销毁任务模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, JSON, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.models import Base


class DataType(str, enum.Enum):
    """数据类型"""
    HDD = "hdd"  # 机械硬盘
    SSD = "ssd"  # 固态硬盘
    USB = "usb"  # U盘
    EXTERNAL_HDD = "external_hdd"  # 移动硬盘
    SERVER = "server"  # 服务器
    VM = "vm"  # 虚拟机
    CLOUD_STORAGE = "cloud_storage"  # 云存储
    PRINTED_DOC = "printed_doc"  # 打印文档
    PAPER_DOC = "paper_doc"  # 纸质文档
    DATABASE = "database"  # 数据库
    LOG_FILE = "log_file"  # 日志文件
    CACHE = "cache"  # 缓存


class DestructionMethod(str, enum.Enum):
    """销毁方法"""
    QUICK_DELETE = "quick_delete"  # 快速删除
    SINGLE_OVERWRITE = "single_overwrite"  # 单次覆写
    MULTI_OVERWRITE = "multi_overwrite"  # 多次覆写
    DOD_5220_22_M = "dod_5220_22_m"  # DoD 5220.22-M标准
    NIST_SP_800_88 = "nist_sp_800_88"  # NIST SP 800-88标准
    CRYPTO_ERASE = "crypto_erase"  # 加密密钥销毁
    PHYSICAL_DESTRUCTION = "physical_destruction"  # 物理销毁
    DEGAUSSING = "degaussing"  # 消磁
    SHREDDING = "shredding"  # 粉碎


class TaskStatus(str, enum.Enum):
    """任务状态"""
    PENDING = "pending"  # 待审批
    APPROVED = "approved"  # 已审批
    REJECTED = "rejected"  # 已拒绝
    IN_PROGRESS = "in_progress"  # 执行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 失败
    CANCELLED = "cancelled"  # 已取消


class DataSensitivity(str, enum.Enum):
    """数据敏感级别"""
    NORMAL = "normal"  # 普通
    SENSITIVE = "sensitive"  # 敏感
    HIGHLY_SENSITIVE = "highly_sensitive"  # 高密级


class DestructionTask(Base):
    """销毁任务表"""
    __tablename__ = "destruction_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(200), nullable=False)  # 任务名称
    description = Column(Text)  # 任务描述
    
    # 数据信息
    data_type = Column(Enum(DataType), nullable=False)  # 数据类型
    data_sensitivity = Column(Enum(DataSensitivity), nullable=False)  # 敏感级别
    device_id = Column(String(100))  # 设备ID
    data_path = Column(String(500))  # 数据路径
    data_size = Column(Float)  # 数据大小（GB）
    extra_metadata = Column(JSON)  # 额外元数据（metadata 是 SQLAlchemy 保留字）
    
    # 销毁方法
    destruction_method = Column(Enum(DestructionMethod))  # 销毁方法（自动匹配或手动指定）
    overwrite_rounds = Column(Integer, default=1)  # 覆写轮数
    standard_compliance = Column(String(50))  # 合规标准（如DoD 5220.22-M）
    
    # 策略信息
    policy_id = Column(Integer, ForeignKey("destruction_policies.id"), nullable=True)
    department = Column(String(100))  # 部门
    project = Column(String(100))  # 项目
    data_tags = Column(JSON)  # 数据标签
    
    # 状态和流程
    status = Column(Enum(TaskStatus), default=TaskStatus.PENDING, nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    approver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approval_comment = Column(Text)  # 审批意见
    
    # 执行信息
    executor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    execution_log = Column(Text)  # 执行日志
    error_message = Column(Text)  # 错误信息
    
    # 验证信息
    verification_passed = Column(Boolean, default=False)  # 验证是否通过
    verification_report = Column(JSON)  # 验证报告
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    creator = relationship("User", foreign_keys=[creator_id], back_populates="created_tasks")
    approver = relationship("User", foreign_keys=[approver_id], back_populates="approved_tasks")
    policy = relationship("DestructionPolicy", back_populates="tasks")
    certificate = relationship("DestructionCertificate", back_populates="task", uselist=False)




