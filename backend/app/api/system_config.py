"""
系统配置相关API
"""
import os
import shutil
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.models.system_config import SystemConfig, SystemLogo
from app.schemas.system_config import (
    SystemConfigCreate, SystemConfigUpdate, SystemConfig as ConfigSchema,
    SystemLogo as LogoSchema
)
from app.services.audit_service import AuditService
from app.models.audit_log import AuditAction
from app.core.config import settings

router = APIRouter()

# Logo存储目录
LOGO_UPLOAD_DIR = Path("uploads/logos")
LOGO_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/configs", response_model=List[ConfigSchema])
async def list_configs(
    is_public: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取系统配置列表"""
    query = db.query(SystemConfig)
    
    # 非管理员只能看到公开配置
    if current_user.role != UserRole.ADMIN:
        query = query.filter(SystemConfig.is_public == True)
    elif is_public is not None:
        query = query.filter(SystemConfig.is_public == is_public)
    
    configs = query.order_by(SystemConfig.config_key).all()
    return configs


@router.get("/configs/{config_key}", response_model=ConfigSchema)
async def get_config(
    config_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取系统配置"""
    config = db.query(SystemConfig).filter(SystemConfig.config_key == config_key).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    # 非管理员只能访问公开配置
    if current_user.role != UserRole.ADMIN and not config.is_public:
        raise HTTPException(status_code=403, detail="无权访问此配置")
    
    return config


@router.post("/configs", response_model=ConfigSchema, status_code=status.HTTP_201_CREATED)
async def create_config(
    config_data: SystemConfigCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """创建系统配置（仅管理员）"""
    # 检查配置键是否已存在
    if db.query(SystemConfig).filter(SystemConfig.config_key == config_data.config_key).first():
        raise HTTPException(status_code=400, detail="配置键已存在")
    
    config = SystemConfig(**config_data.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,  # 使用现有action
        resource_type="config", resource_id=config.id,
        description=f"创建系统配置: {config_data.config_key}"
    )
    
    return config


@router.put("/configs/{config_key}", response_model=ConfigSchema)
async def update_config(
    config_key: str,
    config_data: SystemConfigUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """更新系统配置（仅管理员）"""
    config = db.query(SystemConfig).filter(SystemConfig.config_key == config_key).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    update_data = config_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)
    
    db.commit()
    db.refresh(config)
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="config", resource_id=config.id,
        description=f"更新系统配置: {config_key}"
    )
    
    return config


@router.delete("/configs/{config_key}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_config(
    config_key: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """删除系统配置（仅管理员）"""
    config = db.query(SystemConfig).filter(SystemConfig.config_key == config_key).first()
    if not config:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    db.delete(config)
    db.commit()
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="config", resource_id=config.id,
        description=f"删除系统配置: {config_key}"
    )


@router.get("/logos", response_model=List[LogoSchema])
async def list_logos(
    logo_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取Logo列表"""
    query = db.query(SystemLogo).filter(SystemLogo.is_active == True)
    
    if logo_type:
        query = query.filter(SystemLogo.logo_type == logo_type)
    
    logos = query.order_by(SystemLogo.created_at.desc()).all()
    return logos


@router.post("/logos", response_model=LogoSchema, status_code=status.HTTP_201_CREATED)
async def upload_logo(
    logo_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """上传Logo（仅管理员）"""
    # 验证logo类型
    if logo_type not in ["header", "favicon"]:
        raise HTTPException(status_code=400, detail="logo类型必须是 header 或 favicon")
    
    # 验证文件类型
    allowed_types = {
        "header": ["image/png", "image/jpeg", "image/jpg", "image/gif", "image/svg+xml"],
        "favicon": ["image/png", "image/x-icon", "image/vnd.microsoft.icon", "image/svg+xml"]
    }
    
    if file.content_type not in allowed_types[logo_type]:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file.content_type}，允许的类型: {allowed_types[logo_type]}"
        )
    
    # 保存文件
    file_ext = Path(file.filename).suffix
    file_name = f"{logo_type}_{int(datetime.utcnow().timestamp())}{file_ext}"
    file_path = LOGO_UPLOAD_DIR / file_name
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 禁用同类型的其他logo
        db.query(SystemLogo).filter(
            SystemLogo.logo_type == logo_type,
            SystemLogo.is_active == True
        ).update({"is_active": False})
        
        # 创建logo记录
        logo = SystemLogo(
            logo_type=logo_type,
            file_path=str(file_path),
            file_name=file.filename,
            file_size=file_path.stat().st_size,
            mime_type=file.content_type,
            uploaded_by=current_user.id,
            is_active=True
        )
        db.add(logo)
        db.commit()
        db.refresh(logo)
        
        # 记录审计日志
        AuditService.log_action(
            db, current_user.id, AuditAction.UPDATE_USER,
            resource_type="logo", resource_id=logo.id,
            description=f"上传{logo_type} Logo: {file.filename}"
        )
        
        return logo
        
    except Exception as e:
        # 如果保存失败，删除文件
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}")


@router.get("/logos/{logo_id}/file")
async def get_logo_file(
    logo_id: int,
    db: Session = Depends(get_db)
):
    """获取Logo文件"""
    logo = db.query(SystemLogo).filter(SystemLogo.id == logo_id).first()
    if not logo:
        raise HTTPException(status_code=404, detail="Logo不存在")
    
    file_path = Path(logo.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Logo文件不存在")
    
    return FileResponse(
        path=file_path,
        media_type=logo.mime_type or "image/png",
        filename=logo.file_name
    )


@router.get("/logos/active/{logo_type}")
async def get_active_logo(
    logo_type: str,
    db: Session = Depends(get_db)
):
    """获取激活的Logo（公开接口）"""
    logo = db.query(SystemLogo).filter(
        SystemLogo.logo_type == logo_type,
        SystemLogo.is_active == True
    ).first()
    
    if not logo:
        raise HTTPException(status_code=404, detail="Logo不存在")
    
    file_path = Path(logo.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Logo文件不存在")
    
    return FileResponse(
        path=file_path,
        media_type=logo.mime_type or "image/png",
        filename=logo.file_name
    )


@router.delete("/logos/{logo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_logo(
    logo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """删除Logo（仅管理员）"""
    logo = db.query(SystemLogo).filter(SystemLogo.id == logo_id).first()
    if not logo:
        raise HTTPException(status_code=404, detail="Logo不存在")
    
    # 删除文件
    file_path = Path(logo.file_path)
    if file_path.exists():
        file_path.unlink()
    
    # 记录审计日志
    AuditService.log_action(
        db, current_user.id, AuditAction.UPDATE_USER,
        resource_type="logo", resource_id=logo.id,
        description=f"删除Logo: {logo.file_name}"
    )
    
    db.delete(logo)
    db.commit()

