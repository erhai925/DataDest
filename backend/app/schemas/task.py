"""
销毁任务相关Schema
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.models.task import (
    DataType, DestructionMethod, TaskStatus, DataSensitivity
)


class DestructionTaskBase(BaseModel):
    task_name: str
    description: Optional[str] = None
    data_type: DataType
    data_sensitivity: DataSensitivity
    device_id: Optional[str] = None
    data_path: Optional[str] = None
    data_size: Optional[float] = None
    extra_metadata: Optional[Dict[str, Any]] = None
    department: Optional[str] = None
    project: Optional[str] = None
    data_tags: Optional[List[str]] = None


class DestructionTaskCreate(DestructionTaskBase):
    pass


class DestructionTaskUpdate(BaseModel):
    task_name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None


class DestructionTaskApprove(BaseModel):
    approved: bool
    comment: Optional[str] = None


class DestructionTask(DestructionTaskBase):
    id: int
    destruction_method: Optional[DestructionMethod] = None
    overwrite_rounds: int
    standard_compliance: Optional[str] = None
    policy_id: Optional[int] = None
    status: TaskStatus
    creator_id: int
    approver_id: Optional[int] = None
    approval_comment: Optional[str] = None
    executor_id: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_log: Optional[str] = None
    error_message: Optional[str] = None
    verification_passed: bool
    verification_report: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True




