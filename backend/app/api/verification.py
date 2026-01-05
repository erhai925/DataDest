"""
销毁验证相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.core.verification_engine import VerificationEngine
from app.models.user import User, UserRole
from app.models.task import DestructionTask
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction

router = APIRouter()
verification_engine = VerificationEngine()


@router.post("/verify", response_model=dict)
async def verify_destruction(
    task_id: Optional[int] = None,
    device_path: Optional[str] = None,
    file_path: Optional[str] = None,
    tools: Optional[list] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.AUDITOR, UserRole.OPERATOR))
):
    """
    验证数据是否已彻底销毁
    
    可以通过任务ID、设备路径或文件路径进行验证
    """
    if not task_id and not device_path and not file_path:
        raise HTTPException(status_code=400, detail="必须提供 task_id、device_path 或 file_path 之一")
    
    # 如果提供了任务ID，从任务中获取路径
    if task_id:
        task = db.query(DestructionTask).filter(DestructionTask.id == task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 权限检查
        if current_user.role not in [UserRole.ADMIN, UserRole.AUDITOR]:
            if task.creator_id != current_user.id:
                raise HTTPException(status_code=403, detail="无权访问此任务")
        
        device_path = task.device_id or device_path
        file_path = task.data_path or file_path
    
    # 执行验证
    verification_result = verification_engine.verify_destruction(
        device_path=device_path,
        file_path=file_path,
        tools=tools
    )
    
    # 生成详细报告
    report = verification_engine.generate_verification_report(
        verification_result,
        task_id=task_id
    )
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.VIEW_CERTIFICATE,  # 使用现有action
        resource_type="verification",
        resource_id=task_id,
        description=f"执行销毁验证: {'任务' + str(task_id) if task_id else (device_path or file_path)}"
    )
    
    return report


@router.get("/tools", response_model=dict)
async def list_verification_tools(
    current_user: User = Depends(get_current_user)
):
    """获取可用的验证工具列表"""
    tools_info = {}
    for tool_name, tool_command in verification_engine.recovery_tools.items():
        # 检查工具是否可用
        import subprocess
        try:
            subprocess.run(
                [tool_command, "--version"],
                capture_output=True,
                timeout=2,
                check=True
            )
            tools_info[tool_name] = {
                "available": True,
                "command": tool_command
            }
        except:
            tools_info[tool_name] = {
                "available": False,
                "command": tool_command
            }
    
    return {
        "tools": tools_info,
        "total": len(tools_info),
        "available_count": sum(1 for t in tools_info.values() if t["available"])
    }


