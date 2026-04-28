from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    api_key = Column(String(64), unique=True, index=True, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    ip_whitelist = Column(Text, nullable=True)  # 逗号分隔的IP列表
    enable_ip_whitelist = Column(Boolean, default=False)  # 是否启用IP白名单
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    def check_ip(self, client_ip: str) -> bool:
        """检查IP是否在白名单中"""
        if not self.enable_ip_whitelist or not self.ip_whitelist:
            return True
        allowed_ips = [ip.strip() for ip in self.ip_whitelist.split(',')]
        return client_ip in allowed_ips


class ProtectedRoute(Base):
    __tablename__ = "protected_routes"

    id = Column(Integer, primary_key=True, index=True)
    path_pattern = Column(String(255), nullable=False)    # 路径，如 /api/v1/users
    method = Column(String(10), default="*")              # HTTP方法: GET/POST/PUT/DELETE/*
    require_auth = Column(Boolean, default=True)          # 是否需要鉴权
    description = Column(String(255), nullable=True)      # 接口描述
    is_active = Column(Boolean, default=True)             # 是否启用此规则
    created_at = Column(DateTime, default=datetime.utcnow)
