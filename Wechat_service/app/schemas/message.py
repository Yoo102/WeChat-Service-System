"""Message schemas."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class TextMessage(BaseModel):
    """文本消息"""

    content: str = Field(..., description="文本消息内容")


class MediaMessage(BaseModel):
    """媒体消息（图片/语音/视频）"""

    media_id: str = Field(..., description="媒体文件ID")


class NewsArticle(BaseModel):
    """图文消息文章"""

    thumb_media_id: str = Field(..., description="图文消息缩略图的media_id")
    author: Optional[str] = Field(None, description="作者")
    title: str = Field(..., description="标题")
    content_source_url: Optional[str] = Field(None, description="图文消息的原文地址")
    content: str = Field(..., description="图文消息的具体内容，支持HTML标签")
    digest: Optional[str] = Field(None, description="图文消息的摘要")
    show_cover_pic: int = Field(0, description="是否显示封面，0为不显示，1为显示")
    need_open_comment: int = Field(0, description="是否打开评论，0不打开，1打开")
    only_fans_can_comment: int = Field(0, description="是否粉丝才可评论，0所有人可评论，1粉丝才可评论")


class NewsMessage(BaseModel):
    """图文消息"""

    articles: List[NewsArticle] = Field(..., description="图文消息，一个图文消息支持1到8条图文")


class MessageSendRequest(BaseModel):
    """群发消息请求"""

    touser: List[str] = Field(..., description="接收者OpenID列表，最多10000个")
    msgtype: Literal["text", "image", "voice", "video", "mpnews"] = Field(
        ..., description="消息类型"
    )
    text: Optional[TextMessage] = Field(None, description="文本消息内容")
    image: Optional[MediaMessage] = Field(None, description="图片消息内容")
    voice: Optional[MediaMessage] = Field(None, description="语音消息内容")
    video: Optional[MediaMessage] = Field(None, description="视频消息内容")
    mpnews: Optional[NewsMessage] = Field(None, description="图文消息内容")
    send_ignore_reprint: int = Field(
        0, description="是否忽略原创校验，0为检查，1为忽略"
    )


class MessageSendResponse(BaseModel):
    """群发消息响应"""

    errcode: int = Field(..., description="错误码")
    errmsg: str = Field(..., description="错误信息")
    msg_id: Optional[int] = Field(None, description="消息发送任务的ID")
    msg_data_id: Optional[int] = Field(None, description="消息的数据ID")


class MessageSendLogResponse(BaseModel):
    """群发消息记录响应"""

    id: int
    msg_id: Optional[str]
    msg_data_id: Optional[str]
    msgtype: str
    content: Optional[str]
    media_id: Optional[str]
    send_count: int
    status: str
    errcode: Optional[int]
    errmsg: Optional[str]
    created_at: str

    class Config:
        from_attributes = True
