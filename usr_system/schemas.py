from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str
    is_admin: bool = False
    ip_whitelist: Optional[str] = None
    enable_ip_whitelist: bool = False

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    api_key: str
    is_active: bool
    is_admin: bool
    ip_whitelist: Optional[str]
    enable_ip_whitelist: bool
    created_at: datetime
    last_login: Optional[datetime]

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    is_active: Optional[bool] = None
    ip_whitelist: Optional[str] = None
    enable_ip_whitelist: Optional[bool] = None
    password: Optional[str] = None

class ApiKeyResponse(BaseModel):
    api_key: str
    username: str


# 网关路由相关
class RouteCreate(BaseModel):
    path_pattern: str
    method: str = "*"
    require_auth: bool = True
    description: Optional[str] = None
    is_active: bool = True

class RouteUpdate(BaseModel):
    path_pattern: Optional[str] = None
    method: Optional[str] = None
    require_auth: Optional[bool] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class RouteResponse(BaseModel):
    id: int
    path_pattern: str
    method: str
    require_auth: bool
    description: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class RouteDiscoverResponse(BaseModel):
    imported: int
    skipped: int
    routes: List[RouteResponse]
