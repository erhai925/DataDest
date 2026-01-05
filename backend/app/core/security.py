"""
安全相关功能：密码哈希、JWT Token
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# 配置密码上下文，使用 bcrypt 算法
# 设置 rounds=12 以平衡安全性和性能
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    # bcrypt 限制密码最大 72 字节
    # 如果密码是字符串，确保不超过 72 字节
    if isinstance(password, str):
        password_bytes = password.encode('utf-8')
        if len(password_bytes) > 72:
            # 截断到 72 字节（可能不是完整的 UTF-8 字符）
            password_bytes = password_bytes[:72]
            # 尝试解码，如果失败则使用原始字节
            try:
                password = password_bytes.decode('utf-8')
            except UnicodeDecodeError:
                # 如果截断导致无效 UTF-8，移除最后一个不完整的字符
                while len(password_bytes) > 0:
                    try:
                        password = password_bytes.decode('utf-8')
                        break
                    except UnicodeDecodeError:
                        password_bytes = password_bytes[:-1]
                else:
                    password = password_bytes.decode('utf-8', errors='ignore')
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """解码JWT令牌"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None




