"""
数据销毁系统 - FastAPI主应用
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import engine, get_db
from app.models import Base

# 导入所有模型以确保它们被注册到 Base.metadata
from app.models.user import User  # noqa
from app.models.task import DestructionTask  # noqa
from app.models.certificate import DestructionCertificate  # noqa
from app.models.policy import DestructionPolicy  # noqa
from app.models.audit_log import AuditLog  # noqa
from app.models.system_config import SystemConfig, SystemLogo  # noqa

# 配置所有映射器，确保关系正确解析
from sqlalchemy.orm import configure_mappers
try:
    configure_mappers()
except Exception:
    # 如果配置失败，继续执行（关系会在首次使用时延迟解析）
    pass

from app.api import auth, tasks, certificates, policies, audit, compliance, users, system_config, verification

# 创建数据库表（必须在导入所有模型之后）
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="数据销毁系统 API",
    description="企业级数据销毁管理系统",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Captcha-Id"],
)

# OAuth2 Token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(tasks.router, prefix="/api/tasks", tags=["销毁任务"])
app.include_router(certificates.router, prefix="/api/certificates", tags=["销毁凭证"])
app.include_router(policies.router, prefix="/api/policies", tags=["销毁策略"])
app.include_router(audit.router, prefix="/api/audit", tags=["审计日志"])
app.include_router(compliance.router, prefix="/api/compliance", tags=["合规标准"])
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(system_config.router, prefix="/api/system", tags=["系统配置"])
app.include_router(verification.router, prefix="/api/verification", tags=["销毁验证"])


@app.get("/")
async def root():
    return {
        "message": "数据销毁系统 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}
