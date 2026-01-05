"""
销毁凭证相关API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.certificate import DestructionCertificate
from app.schemas.certificate import DestructionCertificate as CertificateSchema, CertificateVerify
from app.core.certificate_system import CertificateSystem
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction

router = APIRouter()


@router.get("", response_model=List[CertificateSchema])
async def list_certificates(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取凭证列表"""
    query = db.query(DestructionCertificate)
    
    # 权限过滤
    if current_user.role not in [UserRole.ADMIN, UserRole.AUDITOR]:
        # 普通用户只能看自己操作的凭证
        query = query.filter(DestructionCertificate.operator_id == current_user.id)
    
    certificates = query.order_by(DestructionCertificate.created_at.desc()).offset(skip).limit(limit).all()
    return certificates


@router.get("/{certificate_id}", response_model=CertificateSchema)
async def get_certificate(
    certificate_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取凭证详情"""
    certificate = db.query(DestructionCertificate).filter(
        DestructionCertificate.certificate_id == certificate_id
    ).first()
    
    if not certificate:
        raise HTTPException(status_code=404, detail="凭证不存在")
    
    # 权限检查
    if current_user.role not in [UserRole.ADMIN, UserRole.AUDITOR]:
        if certificate.operator_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权访问此凭证")
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.VIEW_CERTIFICATE,
        resource_type="certificate", resource_id=certificate.id,
        description=f"查看销毁凭证: {certificate_id}"
    )
    
    return certificate


@router.post("/{certificate_id}/verify", response_model=dict)
async def verify_certificate(
    certificate_id: str,
    verify_data: CertificateVerify,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.AUDITOR))
):
    """验证凭证的完整性和不可篡改性"""
    result = CertificateSystem.verify_certificate(db, certificate_id)
    return result





