from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import logging

from database import engine, Base, get_db
from models import User
from routes import router as user_router
from gateway import router as gateway_router
from auth import hash_password, generate_api_key, get_current_user
from config import settings

# Configure logging
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时创建数据库表
    Base.metadata.create_all(bind=engine)

    # 创建默认管理员账户
    db = next(get_db())
    admin = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()
    if not admin:
        admin = User(
            username=settings.ADMIN_USERNAME,
            password_hash=hash_password(settings.ADMIN_PASSWORD),
            api_key=generate_api_key(),
            is_admin=True,
            is_active=True
        )
        db.add(admin)
        db.commit()
        logger.info(f"Default admin account created: {settings.ADMIN_USERNAME}")

    yield
    # 关闭时清理

app = FastAPI(
    title="微信服务号用户鉴权系统",
    description="基于API Key的用户认证和授权系统",
    version="0.1.0",
    lifespan=lifespan
)

# CORS配置 - 仅允许特定来源
allowed_origins = [
    "http://localhost:3000",
    "http://localhost:8001",
    "http://127.0.0.1:8001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-API-Key"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(user_router)
app.include_router(gateway_router)

@app.get("/")
async def root():
    """重定向到登录页面"""
    return FileResponse("static/index.html")

@app.get("/api")
async def api_info():
    """API信息"""
    return {
        "message": "微信服务号用户鉴权系统",
        "version": "0.1.0"
    }

@app.get("/api/protected")
async def protected_route(current_user: User = Depends(get_current_user)):
    """受保护的API示例"""
    return {
        "message": "这是一个受保护的API",
        "user": current_user.username,
        "is_admin": current_user.is_admin
    }

if __name__ == "__main__":
    import uvicorn
    import os
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8001"))
    uvicorn.run(app, host=host, port=port)
