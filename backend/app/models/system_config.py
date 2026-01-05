"""
系统配置模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean
from datetime import datetime
from app.models import Base


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    config_key = Column(String(100), unique=True, nullable=False, index=True)  # 配置键
    config_value = Column(Text)  # 配置值（可以是JSON字符串）
    config_type = Column(String(50), default="string")  # 配置类型（string/json/boolean/number）
    description = Column(Text)  # 配置描述
    is_public = Column(Boolean, default=False)  # 是否公开（前端可访问）
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SystemLogo(Base):
    """系统Logo表"""
    __tablename__ = "system_logos"
    
    id = Column(Integer, primary_key=True, index=True)
    logo_type = Column(String(50), nullable=False)  # logo类型（header/favicon）
    file_path = Column(String(500), nullable=False)  # 文件路径
    file_name = Column(String(255), nullable=False)  # 文件名
    file_size = Column(Integer)  # 文件大小（字节）
    mime_type = Column(String(100))  # MIME类型
    uploaded_by = Column(Integer)  # 上传用户ID
    is_active = Column(Boolean, default=True)  # 是否激活
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


