"""Database models."""

from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import all models here to ensure they are registered with Base
from app.models.follower import WeChatFollower
from app.models.message_log import MessageSendLog
from app.models.tag import WeChatTag

__all__ = ["Base", "WeChatFollower", "MessageSendLog", "WeChatTag"]
