"""
系统配置相关Schema
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class SystemConfigBase(BaseModel):
    config_key: str
    config_value: Optional[str] = None
    config_type: str = "string"
    description: Optional[str] = None
    is_public: bool = False


class SystemConfigCreate(SystemConfigBase):
    pass


class SystemConfigUpdate(BaseModel):
    config_value: Optional[str] = None
    config_type: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None


class SystemConfig(SystemConfigBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SystemLogoBase(BaseModel):
    logo_type: str  # header/favicon
    file_name: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None


class SystemLogoCreate(SystemLogoBase):
    file_path: str


class SystemLogo(SystemLogoBase):
    id: int
    file_path: str
    uploaded_by: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


