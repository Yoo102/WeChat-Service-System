#!/usr/bin/env python3
"""
数据库初始化脚本
"""
import logging
from database import engine, Base, SessionLocal
from models import User
from auth import hash_password, generate_api_key
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """初始化数据库表和管理员账户"""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully!")

    db = SessionLocal()
    try:
        # 检查管理员是否已存在
        admin = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()
        if admin:
            logger.info(f"Admin account already exists: {settings.ADMIN_USERNAME}")
        else:
            # 创建管理员账户
            admin = User(
                username=settings.ADMIN_USERNAME,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                api_key=generate_api_key(),
                is_admin=True,
                is_active=True
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
            logger.info("Admin account created successfully!")
            logger.info("Please save the API Key and change the default password!")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
