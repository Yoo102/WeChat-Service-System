"""WeChat follower model."""

from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, Integer, SmallInteger, String, Text

from app.models import Base


class WeChatFollower(Base):
    """微信公众号关注用户表"""

    __tablename__ = "wechat_followers"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    openid = Column(String(64), unique=True, nullable=False, index=True, comment="用户OpenID")
    subscribe = Column(SmallInteger, default=1, comment="是否关注: 0=未关注, 1=已关注")
    nickname = Column(String(128), comment="用户昵称")
    sex = Column(SmallInteger, comment="性别: 0=未知, 1=男, 2=女")
    language = Column(String(32), comment="语言")
    city = Column(String(64), comment="城市")
    province = Column(String(64), comment="省份")
    country = Column(String(64), comment="国家")
    headimgurl = Column(String(512), comment="头像URL")
    subscribe_time = Column(BigInteger, comment="关注时间戳")
    unionid = Column(String(64), index=True, comment="UnionID")
    remark = Column(String(128), comment="备注")
    groupid = Column(Integer, comment="分组ID")
    tagid_list = Column(Text, comment="标签ID列表(JSON)")
    subscribe_scene = Column(String(64), comment="关注场景")
    qr_scene = Column(String(128), comment="二维码场景值")
    qr_scene_str = Column(String(128), comment="二维码场景描述")

    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self):
        return f"<WeChatFollower(openid={self.openid}, nickname={self.nickname})>"
