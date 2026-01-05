"""
数据库模型
"""
from sqlalchemy.ext.declarative import declarative_base

# 先定义 Base，避免循环导入
Base = declarative_base()

# 延迟导入模型，避免循环导入问题
# 这些导入会在需要时进行
__all__ = [
    "Base",
]


