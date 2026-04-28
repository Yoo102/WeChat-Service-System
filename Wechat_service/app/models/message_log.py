"""Message send log model."""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from app.models import Base


class MessageSendLog(Base):
    """群发消息记录表"""

    __tablename__ = "message_send_logs"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    msg_id = Column(String(64), nullable=True, comment="微信返回的消息ID")
    msg_data_id = Column(String(64), nullable=True, comment="消息的数据ID")

    # 消息内容
    msgtype = Column(String(20), nullable=False, comment="消息类型: text/image/voice/video/news")
    content = Column(Text, nullable=True, comment="文本消息内容")
    media_id = Column(String(128), nullable=True, comment="媒体文件ID")

    # 发送目标
    touser = Column(Text, nullable=False, comment="接收者OpenID列表(JSON)")
    send_count = Column(Integer, default=0, comment="发送用户数量")

    # 发送状态
    status = Column(String(20), default="pending", comment="发送状态: pending/success/failed")
    errcode = Column(Integer, nullable=True, comment="错误码")
    errmsg = Column(String(255), nullable=True, comment="错误信息")

    # 原创校验
    send_ignore_reprint = Column(Boolean, default=False, comment="是否忽略原创校验")

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    def __repr__(self):
        return f"<MessageSendLog(id={self.id}, msgtype={self.msgtype}, status={self.status})>"
