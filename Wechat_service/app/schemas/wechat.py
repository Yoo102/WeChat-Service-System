"""WeChat related schemas."""

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class MenuButton(BaseModel):
    """微信菜单按钮基础模型"""

    name: str = Field(..., min_length=1, max_length=16, description="菜单名称")


class ClickButton(MenuButton):
    """点击推事件按钮"""

    type: Literal["click"] = "click"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class ViewButton(MenuButton):
    """跳转 URL 按钮"""

    type: Literal["view"] = "view"
    url: HttpUrl = Field(..., description="网页链接")


class MiniprogramButton(MenuButton):
    """小程序按钮"""

    type: Literal["miniprogram"] = "miniprogram"
    url: HttpUrl = Field(..., description="备用网页链接")
    appid: str = Field(..., description="小程序 appid")
    pagepath: str = Field(..., description="小程序页面路径")


class ScancodeWaitMsgButton(MenuButton):
    """扫码推事件且弹出"消息接收中"提示框"""

    type: Literal["scancode_waitmsg"] = "scancode_waitmsg"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class ScancodePushButton(MenuButton):
    """扫码推事件"""

    type: Literal["scancode_push"] = "scancode_push"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class PicPhotoOrAlbumButton(MenuButton):
    """弹出拍照或者相册发图"""

    type: Literal["pic_photo_or_album"] = "pic_photo_or_album"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class PicWeixinButton(MenuButton):
    """弹出微信相册发图器"""

    type: Literal["pic_weixin"] = "pic_weixin"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class LocationSelectButton(MenuButton):
    """弹出地理位置选择器"""

    type: Literal["location_select"] = "location_select"
    key: str = Field(..., min_length=1, max_length=128, description="菜单 KEY 值")


class MediaIdButton(MenuButton):
    """下发消息（除文本消息）"""

    type: Literal["media_id"] = "media_id"
    media_id: str = Field(..., description="调用新增永久素材接口返回的合法 media_id")


class ViewLimitedButton(MenuButton):
    """跳转图文消息 URL"""

    type: Literal["view_limited"] = "view_limited"
    media_id: str = Field(..., description="调用新增永久素材接口返回的合法 media_id")


# 子菜单按钮类型联合
SubButton = (
    ClickButton
    | ViewButton
    | MiniprogramButton
    | ScancodeWaitMsgButton
    | ScancodePushButton
    | PicPhotoOrAlbumButton
    | PicWeixinButton
    | LocationSelectButton
    | MediaIdButton
    | ViewLimitedButton
)


class ParentButton(MenuButton):
    """带子菜单的一级菜单按钮"""

    sub_button: list[SubButton] = Field(
        ..., min_length=1, max_length=5, description="二级菜单数组"
    )


# 一级菜单按钮类型联合
TopButton = (
    ClickButton
    | ViewButton
    | MiniprogramButton
    | ScancodeWaitMsgButton
    | ScancodePushButton
    | PicPhotoOrAlbumButton
    | PicWeixinButton
    | LocationSelectButton
    | MediaIdButton
    | ViewLimitedButton
    | ParentButton
)


class MenuCreate(BaseModel):
    """创建自定义菜单请求"""

    button: list[TopButton] = Field(
        ..., min_length=1, max_length=3, description="一级菜单数组，最多 3 个"
    )


class MenuResponse(BaseModel):
    """微信 API 响应"""

    errcode: int = Field(..., description="错误码，0 表示成功")
    errmsg: str = Field(..., description="错误信息")


class MenuGetResponse(BaseModel):
    """获取菜单响应"""

    menu: MenuCreate | None = Field(None, description="自定义菜单配置")
    errcode: int | None = Field(None, description="错误码")
    errmsg: str | None = Field(None, description="错误信息")
