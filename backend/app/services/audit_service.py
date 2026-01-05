"""
审计服务
"""
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog, AuditAction
from typing import Optional, Dict, Any


class AuditService:
    """审计日志服务"""
    
    @staticmethod
    def log_action(
        db: Session,
        user_id: int,
        action: AuditAction,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
        description: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """记录审计日志"""
        # 获取用户名
        from app.models.user import User
        user = db.query(User).filter(User.id == user_id).first()
        username = user.username if user else "unknown"
        
        log = AuditLog(
            action=action,
            user_id=user_id,
            username=username,
            resource_type=resource_type,
            resource_id=resource_id,
            description=description,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.add(log)
        db.commit()





