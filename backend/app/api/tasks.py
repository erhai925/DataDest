"""
销毁任务相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.task import DestructionTask, TaskStatus, DestructionMethod
from app.schemas.task import (
    DestructionTaskCreate, DestructionTaskUpdate,
    DestructionTaskApprove, DestructionTask as TaskSchema
)
from app.core.policy_engine import PolicyEngine
from app.core.destruction_engine import DestructionEngine
from app.core.physical_destruction import PhysicalDestructionTool
from app.core.remote_destruction import RemoteDestructionService
from app.core.certificate_system import CertificateSystem
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction

router = APIRouter()
destruction_engine = DestructionEngine()
physical_destruction = PhysicalDestructionTool()
remote_destruction = RemoteDestructionService()


@router.post("", response_model=TaskSchema, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: DestructionTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建销毁任务"""
    # 自动匹配策略
    policy = PolicyEngine.match_policy(
        db,
        task_data.data_sensitivity,
        task_data.data_type,
        task_data.department,
        task_data.project,
        task_data.data_tags
    )
    
    if policy:
        destruction_method = policy.destruction_method
        overwrite_rounds = policy.overwrite_rounds
        standard_compliance = policy.standard_compliance
        require_approval = policy.require_approval
        policy_id = policy.id
    else:
        # 使用默认策略
        default = PolicyEngine.get_default_policy(
            task_data.data_sensitivity,
            task_data.data_type
        )
        destruction_method = default["destruction_method"]
        overwrite_rounds = default["overwrite_rounds"]
        standard_compliance = default["standard_compliance"]
        require_approval = default["require_approval"]
        policy_id = None
    
    # 创建任务
    task = DestructionTask(
        **task_data.model_dump(),
        destruction_method=destruction_method,
        overwrite_rounds=overwrite_rounds,
        standard_compliance=standard_compliance,
        policy_id=policy_id,
        creator_id=current_user.id,
        status=TaskStatus.PENDING if require_approval else TaskStatus.APPROVED
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.CREATE_TASK,
        resource_type="task", resource_id=task.id,
        description=f"创建销毁任务: {task.task_name}"
    )
    
    return task


@router.get("", response_model=List[TaskSchema])
async def list_tasks(
    status_filter: Optional[TaskStatus] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取任务列表"""
    query = db.query(DestructionTask)
    
    # 权限过滤：普通用户只能看自己创建的任务
    if current_user.role not in [UserRole.ADMIN, UserRole.AUDITOR, UserRole.APPROVER]:
        query = query.filter(DestructionTask.creator_id == current_user.id)
    
    if status_filter:
        query = query.filter(DestructionTask.status == status_filter)
    
    tasks = query.order_by(DestructionTask.created_at.desc()).offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskSchema)
async def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取任务详情"""
    task = db.query(DestructionTask).filter(DestructionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 权限检查
    if current_user.role not in [UserRole.ADMIN, UserRole.AUDITOR, UserRole.APPROVER]:
        if task.creator_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权访问此任务")
    
    return task


@router.post("/{task_id}/approve", response_model=TaskSchema)
async def approve_task(
    task_id: int,
    approval: DestructionTaskApprove,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.APPROVER))
):
    """审批任务"""
    task = db.query(DestructionTask).filter(DestructionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status != TaskStatus.PENDING:
        raise HTTPException(status_code=400, detail="任务状态不允许审批")
    
    if approval.approved:
        task.status = TaskStatus.APPROVED
        task.approver_id = current_user.id
        task.approval_comment = approval.comment
    else:
        task.status = TaskStatus.REJECTED
        task.approver_id = current_user.id
        task.approval_comment = approval.comment
    
    db.commit()
    db.refresh(task)
    
    # 记录审计日志
    action = AuditAction.APPROVE_TASK if approval.approved else AuditAction.REJECT_TASK
    AuditService.log_action(
        db, current_user.id, action,
        resource_type="task", resource_id=task.id,
        description=f"{'批准' if approval.approved else '拒绝'}任务: {task.task_name}"
    )
    
    return task


@router.post("/{task_id}/execute", response_model=TaskSchema)
async def execute_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.OPERATOR))
):
    """执行销毁任务"""
    task = db.query(DestructionTask).filter(DestructionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task.status != TaskStatus.APPROVED:
        raise HTTPException(status_code=400, detail="任务未审批，无法执行")
    
    # 更新任务状态
    task.status = TaskStatus.IN_PROGRESS
    task.executor_id = current_user.id
    task.started_at = datetime.utcnow()
    db.commit()
    
    try:
        # 根据销毁方法类型选择执行引擎
        if task.destruction_method in [DestructionMethod.DEGAUSSING, DestructionMethod.SHREDDING, DestructionMethod.PHYSICAL_DESTRUCTION]:
            # 物理销毁
            method_map = {
                DestructionMethod.DEGAUSSING: "degaussing",
                DestructionMethod.SHREDDING: "shredding",
                DestructionMethod.PHYSICAL_DESTRUCTION: "shredding"
            }
            result = physical_destruction.physical_destroy(
                task.device_id or task.data_path or "",
                method=method_map.get(task.destruction_method, "shredding")
            )
        elif task.data_type.value in ["server", "vm"] and task.device_id:
            # 远程销毁（适用于服务器、虚拟机等）
            # 从device_id中提取IP地址（格式：ip:port 或 ip）
            device_info = task.device_id.split(":")
            target_ip = device_info[0]
            target_port = int(device_info[1]) if len(device_info) > 1 else None
            
            result = remote_destruction.send_destruction_command(
                target_ip=target_ip,
                target_port=target_port,
                device_path=task.data_path,
                method=task.destruction_method.value if task.destruction_method else "overwrite",
                rounds=task.overwrite_rounds
            )
        elif task.destruction_method == DestructionMethod.CRYPTO_ERASE:
            # 加密密钥销毁
            result = destruction_engine.crypto_erase(task.device_id or task.data_path or "")
        elif task.data_path:
            # 逻辑销毁（覆写、删除等）
            result = destruction_engine.destroy_file(
                task.data_path,
                task.destruction_method,
                task.overwrite_rounds,
                verify=True
            )
        else:
            raise ValueError("数据路径或设备ID未指定")
        
        # 更新任务结果
        task.status = TaskStatus.COMPLETED if result.get("success") else TaskStatus.FAILED
        task.completed_at = datetime.utcnow()
        task.execution_log = str(result)
        task.verification_passed = result.get("verification_passed", False)
        task.verification_report = result
        task.error_message = result.get("error")
        
        # 生成销毁凭证
        if result.get("success") and task.verification_passed:
            certificate = CertificateSystem.generate_certificate(
                db, task, current_user.id, current_user.full_name or current_user.username,
                result
            )
        
    except Exception as e:
        task.status = TaskStatus.FAILED
        task.error_message = str(e)
        task.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(task)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.EXECUTE_TASK,
        resource_type="task", resource_id=task.id,
        description=f"执行销毁任务: {task.task_name}"
    )
    
    return task


@router.post("/{task_id}/cancel", response_model=TaskSchema)
async def cancel_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """取消任务"""
    task = db.query(DestructionTask).filter(DestructionTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 权限检查：只有创建者或管理员可以取消
    if task.creator_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="无权取消此任务")
    
    if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
        raise HTTPException(status_code=400, detail="任务已完成或失败，无法取消")
    
    task.status = TaskStatus.CANCELLED
    db.commit()
    db.refresh(task)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.CANCEL_TASK,
        resource_type="task", resource_id=task.id,
        description=f"取消任务: {task.task_name}"
    )
    
    return task


