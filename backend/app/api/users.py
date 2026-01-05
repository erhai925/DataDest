"""
用户管理相关API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole
from app.schemas.user import (
    UserCreate, UserUpdate, User as UserSchema, UserPasswordUpdate
)
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction

router = APIRouter()


@router.get("", response_model=List[UserSchema])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    role: Optional[UserRole] = None,
    department: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """获取用户列表（仅管理员）"""
    query = db.query(User)
    
    # 过滤条件
    if role:
        query = query.filter(User.role == role)
    if department:
        query = query.filter(User.department == department)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserSchema)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户详情"""
    # 普通用户只能查看自己的信息
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="无权访问此用户信息")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return user


@router.post("", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """创建新用户（仅管理员）"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="邮箱已存在")
    
    # 创建用户
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        department=user_data.department,
        role=user_data.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.CREATE_USER,
        resource_type="user", resource_id=db_user.id,
        description=f"创建用户: {user_data.username}"
    )
    
    return db_user


@router.put("/{user_id}", response_model=UserSchema)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 权限检查：普通用户只能修改自己的信息（不能修改角色和状态）
    if current_user.role != UserRole.ADMIN:
        if current_user.id != user_id:
            raise HTTPException(status_code=403, detail="无权修改此用户信息")
        # 普通用户不能修改角色和激活状态
        if user_data.role is not None or user_data.is_active is not None:
            raise HTTPException(status_code=403, detail="无权修改角色或激活状态")
    
    # 检查邮箱是否被其他用户使用
    if user_data.email and user_data.email != user.email:
        if db.query(User).filter(User.email == user_data.email, User.id != user_id).first():
            raise HTTPException(status_code=400, detail="邮箱已被其他用户使用")
    
    # 更新用户信息
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="user", resource_id=user.id,
        description=f"更新用户: {user.username}"
    )
    
    return user


@router.put("/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
async def update_user_password(
    user_id: int,
    password_data: UserPasswordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """修改用户密码"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 权限检查：普通用户只能修改自己的密码
    if current_user.role != UserRole.ADMIN:
        if current_user.id != user_id:
            raise HTTPException(status_code=403, detail="无权修改此用户密码")
        # 验证旧密码
        if not verify_password(password_data.old_password, user.hashed_password):
            raise HTTPException(status_code=400, detail="旧密码错误")
    
    # 更新密码
    user.hashed_password = get_password_hash(password_data.new_password)
    db.commit()
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="user", resource_id=user.id,
        description=f"修改用户密码: {user.username}"
    )


@router.put("/{user_id}/activate", response_model=UserSchema)
async def activate_user(
    user_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """激活/禁用用户（仅管理员）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能禁用自己")
    
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    
    # 记录审计日志
    action = "激活" if is_active else "禁用"
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="user", resource_id=user.id,
        description=f"{action}用户: {user.username}"
    )
    
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """删除用户（仅管理员）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="不能删除自己")
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.DELETE_USER,
        resource_type="user", resource_id=user.id,
        description=f"删除用户: {user.username}"
    )
    
    db.delete(user)
    db.commit()


