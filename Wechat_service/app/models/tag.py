"""WeChat tag model."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.models import Base


class WeChatTag(Base):
    """微信公众号标签表"""

    __tablename__ = "wechat_tags"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    tag_id = Column(Integer, unique=True, nullable=False, index=True, comment="微信标签ID")
    name = Column(String(128), nullable=False, comment="标签名称")
    count = Column(Integer, default=0, comment="标签下的用户数")

    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self):
        return f"<WeChatTag(tag_id={self.tag_id}, name={self.name})>"
