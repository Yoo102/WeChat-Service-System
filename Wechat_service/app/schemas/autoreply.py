"""Auto reply schemas."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class ReplyContent(BaseModel):
    """回复内容"""

    type: Literal["text", "img", "voice", "video", "news"] = Field(..., description="消息类型")
    content: Optional[str] = Field(None, description="文本内容")
    media_id: Optional[str] = Field(None, description="媒体ID")


class AddFriendAutoReplyInfo(BaseModel):
    """添加好友自动回复信息"""

    type: Literal["text", "img", "voice", "video"] = Field(..., description="消息类型")
    content: Optional[str] = Field(None, description="文本内容")


class MessageDefaultAutoReplyInfo(BaseModel):
    """消息自动回复信息"""

    type: Literal["text", "img", "voice", "video"] = Field(..., description="消息类型")
    content: Optional[str] = Field(None, description="文本内容")


class KeywordListItem(BaseModel):
    """关键词列表项"""

    rule_name: str = Field(..., description="规则名称")
    create_time: int = Field(..., description="创建时间")
    reply_mode: Literal["reply_all", "random_one"] = Field(..., description="回复模式")
    keyword_list_info: List[dict] = Field(..., description="关键词列表")
    reply_list_info: List[ReplyContent] = Field(..., description="回复列表")


class KeywordAutoReplyInfo(BaseModel):
    """关键词自动回复信息"""

    list: List[KeywordListItem] = Field(default_factory=list, description="关键词自动回复列表")


class AutoReplyInfoResponse(BaseModel):
    """自动回复规则响应"""

    is_add_friend_reply_open: int = Field(..., description="是否开启添加好友自动回复，0=关闭，1=开启")
    is_autoreply_open: int = Field(..., description="是否开启关键词自动回复，0=关闭，1=开启")
    add_friend_autoreply_info: Optional[AddFriendAutoReplyInfo] = Field(
        None, description="添加好友自动回复信息"
    )
    message_default_autoreply_info: Optional[MessageDefaultAutoReplyInfo] = Field(
        None, description="消息自动回复信息"
    )
    keyword_autoreply_info: Optional[KeywordAutoReplyInfo] = Field(
        None, description="关键词自动回复信息"
    )
