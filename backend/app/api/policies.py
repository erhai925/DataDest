"""
销毁策略相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.policy import DestructionPolicy
from app.schemas.policy import (
    PolicyCreate, PolicyUpdate, DestructionPolicy as PolicySchema
)
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction

router = APIRouter()


@router.post("", response_model=PolicySchema, status_code=status.HTTP_201_CREATED)
async def create_policy(
    policy_data: PolicyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """创建销毁策略"""
    policy = DestructionPolicy(**policy_data.model_dump(), created_by=current_user.id)
    db.add(policy)
    db.commit()
    db.refresh(policy)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.CREATE_POLICY,
        resource_type="policy", resource_id=policy.id,
        description=f"创建销毁策略: {policy.policy_name}"
    )
    
    return policy


@router.get("", response_model=List[PolicySchema])
async def list_policies(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取策略列表"""
    policies = db.query(DestructionPolicy).order_by(
        DestructionPolicy.priority.desc(), DestructionPolicy.created_at.desc()
    ).all()
    return policies


@router.get("/{policy_id}", response_model=PolicySchema)
async def get_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取策略详情"""
    policy = db.query(DestructionPolicy).filter(DestructionPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="策略不存在")
    return policy


@router.put("/{policy_id}", response_model=PolicySchema)
async def update_policy(
    policy_id: int,
    policy_data: PolicyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """更新策略"""
    policy = db.query(DestructionPolicy).filter(DestructionPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    update_data = policy_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(policy, field, value)
    
    db.commit()
    db.refresh(policy)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_POLICY,
        resource_type="policy", resource_id=policy.id,
        description=f"更新销毁策略: {policy.policy_name}"
    )
    
    return policy


@router.delete("/{policy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_policy(
    policy_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """删除策略"""
    policy = db.query(DestructionPolicy).filter(DestructionPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.DELETE_POLICY,
        resource_type="policy", resource_id=policy.id,
        description=f"删除销毁策略: {policy.policy_name}"
    )
    
    db.delete(policy)
    db.commit()





