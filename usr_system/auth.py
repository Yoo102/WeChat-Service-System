import secrets
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from bcrypt import hashpw, gensalt, checkpw
from database import get_db
from models import User
from config import settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def generate_api_key() -> str:
    """生成随机API密钥"""
    return secrets.token_urlsafe(32)

def hash_password(password: str) -> str:
    """使用 bcrypt 进行密码哈希"""
    return hashpw(password.encode(), gensalt()).decode()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return checkpw(plain_password.encode(), hashed_password.encode())

async def get_current_user(
    request: Request,
    api_key: str = Depends(api_key_header),
    db: Session = Depends(get_db)
) -> User:
    """验证API Key并返回当前用户"""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少API Key"
        )

    user = db.query(User).filter(User.api_key == api_key).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的API Key"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )

    # 检查IP白名单（用户级别控制）
    if user.enable_ip_whitelist and user.ip_whitelist:
        client_ip = request.client.host
        if not user.check_ip(client_ip):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"IP地址 {client_ip} 不在白名单中"
            )

    return user

async def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """验证管理员权限"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user
