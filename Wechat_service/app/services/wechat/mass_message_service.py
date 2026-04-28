"""WeChat mass message service."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.services.wechat.token_service import TokenService, WeChatAPIError

logger = logging.getLogger(__name__)


class MassMessageService:
    """微信公众号群发消息服务"""

    def __init__(self):
        self.token_service = TokenService()

    def send_text_to_tag(self, tag_id: int, content: str) -> dict[str, Any]:
        """
        向指定标签用户发送文本消息

        Args:
            tag_id: 微信标签ID
            content: 消息内容

        Returns:
            发送结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/message/mass/sendall"
        params = {"access_token": access_token}
        payload = {
            "filter": {"is_to_all": False, "tag_id": tag_id},
            "text": {"content": content},
            "msgtype": "text",
        }

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to send mass message: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        msg_id = result.get("msg_id")
        logger.info(f"Mass message sent to tag {tag_id}: msg_id={msg_id}")
        return {"msg_id": msg_id, "tag_id": tag_id}

    def send_image_to_tag(self, tag_id: int, media_id: str) -> dict[str, Any]:
        """
        向指定标签用户发送图片消息

        Args:
            tag_id: 微信标签ID
            media_id: 图片素材ID

        Returns:
            发送结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/message/mass/sendall"
        params = {"access_token": access_token}
        payload = {
            "filter": {"is_to_all": False, "tag_id": tag_id},
            "image": {"media_id": media_id},
            "msgtype": "image",
        }

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to send mass message: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        msg_id = result.get("msg_id")
        logger.info(f"Mass image sent to tag {tag_id}: msg_id={msg_id}")
        return {"msg_id": msg_id, "tag_id": tag_id}

    def send_news_to_tag(self, tag_id: int, media_ids: list[str]) -> dict[str, Any]:
        """
        向指定标签用户发送图文消息

        Args:
            tag_id: 微信标签ID
            media_ids: 图文素材ID列表

        Returns:
            发送结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/message/mass/sendall"
        params = {"access_token": access_token}
        payload = {
            "filter": {"is_to_all": False, "tag_id": tag_id},
            "mpnews": {"media_id": media_ids[0]} if media_ids else {},
            "msgtype": "mpnews",
        }

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to send mass message: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        msg_id = result.get("msg_id")
        logger.info(f"Mass news sent to tag {tag_id}: msg_id={msg_id}")
        return {"msg_id": msg_id, "tag_id": tag_id}

    def send_text_to_openids(self, openid_list: list[str], content: str) -> dict[str, Any]:
        """
        向指定用户列表发送文本消息

        Args:
            openid_list: 用户OpenID列表
            content: 消息内容

        Returns:
            发送结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/message/mass/send"
        params = {"access_token": access_token}
        payload = {
            "touser": openid_list,
            "text": {"content": content},
            "msgtype": "text",
        }

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to send mass message: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        msg_id = result.get("msg_id")
        logger.info(f"Mass message sent to {len(openid_list)} users: msg_id={msg_id}")
        return {"msg_id": msg_id, "count": len(openid_list)}

    def get_mass_message_status(self, msg_id: str) -> dict[str, Any]:
        """
        获取群发消息的发送状态

        Args:
            msg_id: 消息ID

        Returns:
            发送状态
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/message/mass/get"
        params = {"access_token": access_token}
        payload = {"msg_id": msg_id}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to get mass message status: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        return result
