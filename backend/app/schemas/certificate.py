"""
销毁凭证相关Schema
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class DestructionCertificate(BaseModel):
    id: int
    certificate_id: str
    task_id: int
    destruction_time: datetime
    operator_id: int
    operator_name: str
    device_id: Optional[str] = None
    data_type: str
    destruction_method: str
    standard_compliance: Optional[str] = None
    overwrite_rounds: Optional[int] = None
    verification_passed: bool
    verification_report: Dict[str, Any]
    verification_details: Optional[str] = None
    previous_hash: Optional[str] = None
    current_hash: str
    merkle_root: Optional[str] = None
    extra_metadata: Optional[Dict[str, Any]] = None
    is_valid: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class CertificateVerify(BaseModel):
    certificate_id: str
    expected_hash: Optional[str] = None




