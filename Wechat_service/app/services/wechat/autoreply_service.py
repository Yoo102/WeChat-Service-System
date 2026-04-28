"""WeChat auto reply service."""

import logging
from typing import Any, Dict

import httpx

from app.services.wechat.token_service import TokenService, WeChatAPIError

logger = logging.getLogger(__name__)


class AutoReplyService:
    """微信公众号自动回复服务"""

    def __init__(self):
        self.token_service = TokenService()

    def get_autoreply_info(self) -> Dict[str, Any]:
        """
        获取公众号当前使用的自动回复规则

        Returns:
            Dict[str, Any]: 自动回复规则信息

        Raises:
            WeChatAPIError: 调用微信API失败时抛出
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/get_current_autoreply_info"
        params = {"access_token": access_token}

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            logger.error(f"Failed to get autoreply info: {exc}")
            raise WeChatAPIError(f"Failed to get autoreply info: {exc}") from exc

        # 检查错误码
        if "errcode" in payload and payload["errcode"] != 0:
            errcode = payload.get("errcode", "unknown")
            errmsg = payload.get("errmsg", "unknown error")
            logger.warning(f"WeChat API error: {errcode} {errmsg}")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        return payload
