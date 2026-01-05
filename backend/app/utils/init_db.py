"""
初始化数据库：创建默认管理员用户
"""
from sqlalchemy.orm import Session
from app.core.database import engine, SessionLocal
from app.core.security import get_password_hash
from app.models import Base

# 导入所有模型以确保关系正确解析
from app.models.user import User, UserRole
from app.models.task import DestructionTask  # noqa
from app.models.certificate import DestructionCertificate  # noqa
from app.models.policy import DestructionPolicy  # noqa
from app.models.audit_log import AuditLog  # noqa

# 配置映射器以确保关系正确解析
from sqlalchemy.orm import configure_mappers
try:
    configure_mappers()
except Exception:
    # 如果配置失败，关系会在首次使用时延迟解析
    pass

# 创建所有表（如果不存在）
Base.metadata.create_all(bind=engine)


def init_db():
    """初始化数据库，创建默认管理员"""
    db: Session = SessionLocal()
    
    try:
        # 检查是否已存在管理员
        admin = db.query(User).filter(User.username == "admin").first()
        if admin:
            print("管理员用户已存在")
            return
        
        # 创建默认管理员
        admin = User(
            username="admin",
            email="admin@example.com",
            hashed_password=get_password_hash("admin123"),
            full_name="系统管理员",
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin)
        db.commit()
        print("默认管理员创建成功！")
        print("用户名: admin")
        print("密码: admin123")
        print("请登录后立即修改密码！")
        
    except Exception as e:
        print(f"初始化失败: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()




