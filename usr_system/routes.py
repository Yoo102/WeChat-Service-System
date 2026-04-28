from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from database import get_db
from models import User
from schemas import UserCreate, UserLogin, UserResponse, UserUpdate, ApiKeyResponse
from auth import (
    generate_api_key,
    hash_password,
    verify_password,
    get_current_user,
    get_admin_user
)

router = APIRouter(prefix="/api/users", tags=["用户管理"])

@router.post("/register", response_model=ApiKeyResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    # 创建新用户
    new_user = User(
        username=user_data.username,
        password_hash=hash_password(user_data.password),
        api_key=generate_api_key(),
        is_admin=False,  # 注册用户默认非管理员
        ip_whitelist=user_data.ip_whitelist,
        enable_ip_whitelist=user_data.enable_ip_whitelist
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return ApiKeyResponse(api_key=new_user.api_key, username=new_user.username)

@router.post("/login", response_model=ApiKeyResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.username == credentials.username).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )

    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    db.commit()

    return ApiKeyResponse(api_key=user.api_key, username=user.username)

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user

@router.post("/admin/create", response_model=ApiKeyResponse, status_code=status.HTTP_201_CREATED)
async def admin_create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """管理员创建用户"""
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    new_user = User(
        username=user_data.username,
        password_hash=hash_password(user_data.password),
        api_key=generate_api_key(),
        is_admin=user_data.is_admin,
        ip_whitelist=user_data.ip_whitelist,
        enable_ip_whitelist=user_data.enable_ip_whitelist
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return ApiKeyResponse(api_key=new_user.api_key, username=new_user.username)

@router.get("/admin/list", response_model=List[UserResponse])
async def admin_list_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """管理员查看所有用户"""
    users = db.query(User).all()
    return users

@router.put("/admin/update/{user_id}", response_model=UserResponse)
async def admin_update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """管理员更新用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    if user_update.is_active is not None:
        user.is_active = user_update.is_active
    if user_update.ip_whitelist is not None:
        user.ip_whitelist = user_update.ip_whitelist
    if user_update.enable_ip_whitelist is not None:
        user.enable_ip_whitelist = user_update.enable_ip_whitelist
    if user_update.password:
        user.password_hash = hash_password(user_update.password)

    db.commit()
    db.refresh(user)
    return user

@router.delete("/admin/delete/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """管理员删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    if user.is_admin and user.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己"
        )

    db.delete(user)
    db.commit()

@router.post("/admin/regenerate-key/{user_id}", response_model=ApiKeyResponse)
async def admin_regenerate_api_key(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """管理员重新生成用户API Key"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    user.api_key = generate_api_key()
    db.commit()
    db.refresh(user)

    return ApiKeyResponse(api_key=user.api_key, username=user.username)
