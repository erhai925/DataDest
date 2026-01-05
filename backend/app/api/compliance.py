"""
合规标准相关API
"""
from fastapi import APIRouter
from app.core.compliance_standards import list_all_standards, get_standard_config

router = APIRouter()


@router.get("/standards")
async def list_standards():
    """获取所有合规标准列表"""
    return list_all_standards()


@router.get("/standards/{standard_name}")
async def get_standard(standard_name: str):
    """获取特定合规标准配置"""
    config = get_standard_config(standard_name)
    if not config:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="标准不存在")
    return config





