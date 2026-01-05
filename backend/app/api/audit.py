"""
审计日志相关API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import require_role, get_current_user
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog
from app.schemas.audit import AuditLog as AuditLogSchema, AuditLogQuery

router = APIRouter()


@router.get("", response_model=List[AuditLogSchema])
async def list_audit_logs(
    query: AuditLogQuery = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.AUDITOR))
):
    """获取审计日志列表"""
    q = db.query(AuditLog)
    
    if query.action:
        q = q.filter(AuditLog.action == query.action)
    if query.user_id:
        q = q.filter(AuditLog.user_id == query.user_id)
    if query.resource_type:
        q = q.filter(AuditLog.resource_type == query.resource_type)
    if query.resource_id:
        q = q.filter(AuditLog.resource_id == query.resource_id)
    if query.start_date:
        q = q.filter(AuditLog.created_at >= query.start_date)
    if query.end_date:
        q = q.filter(AuditLog.created_at <= query.end_date)
    
    logs = q.order_by(AuditLog.created_at.desc()).offset(
        (query.page - 1) * query.page_size
    ).limit(query.page_size).all()
    
    return logs


