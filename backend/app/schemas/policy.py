"""
销毁策略相关Schema
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.task import DataSensitivity, DestructionMethod
from app.models.policy import PolicyStatus


class PolicyBase(BaseModel):
    policy_name: str
    description: Optional[str] = None
    data_sensitivity: Optional[DataSensitivity] = None
    department: Optional[str] = None
    project: Optional[str] = None
    data_tags: Optional[List[str]] = None
    data_types: Optional[List[str]] = None
    destruction_method: DestructionMethod
    overwrite_rounds: int = 1
    standard_compliance: Optional[str] = None
    require_approval: bool = True
    approval_roles: Optional[List[str]] = None
    verify_after_destruction: bool = True
    priority: int = 0


class PolicyCreate(PolicyBase):
    pass


class PolicyUpdate(BaseModel):
    policy_name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[PolicyStatus] = None
    overwrite_rounds: Optional[int] = None
    require_approval: Optional[bool] = None
    priority: Optional[int] = None


class DestructionPolicy(PolicyBase):
    id: int
    status: PolicyStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


