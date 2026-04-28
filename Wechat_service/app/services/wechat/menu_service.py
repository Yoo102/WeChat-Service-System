"""WeChat custom menu service."""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from app.core.config import settings
from app.schemas.wechat import MenuCreate, MenuResponse
from app.services.wechat.token_service import (
    TokenService,
    WeChatAPIError,
    WeChatConfigError,
)

logger = logging.getLogger(__name__)


class MenuService:
    """Manage WeChat custom menus."""

    api_base = "https://api.weixin.qq.com/cgi-bin/menu"

    def __init__(self, token_service: TokenService | None = None):
        self.token_service = token_service or TokenService()

    def create_menu(self, menu_config: MenuCreate) -> dict[str, Any]:
        """Create custom menu.

        Args:
            menu_config: Menu configuration

        Returns:
            API response with errcode and errmsg

        Raises:
            WeChatConfigError: If WeChat config is invalid
            WeChatAPIError: If API call fails
        """
        try:
            token = self.token_service.get_access_token()
        except (WeChatConfigError, WeChatAPIError) as exc:
            logger.error("Failed to get access token: %s", exc)
            raise

        url = f"{self.api_base}/create"
        params = {"access_token": token}

        try:
            response = httpx.post(
                url,
                params=params,
                json=menu_config.model_dump(mode="json"),
                timeout=10.0,
            )
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            logger.error("Failed to create menu: %s", exc)
            raise WeChatAPIError(f"Failed to create menu: {exc}") from exc

        errcode = result.get("errcode", -1)
        errmsg = result.get("errmsg", "unknown error")

        if errcode != 0:
            logger.error("WeChat API error: %s %s", errcode, errmsg)
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        logger.info("Menu created successfully")
        return result

    def get_menu(self) -> dict[str, Any]:
        """Get current custom menu.

        Returns:
            Menu configuration or error response

        Raises:
            WeChatConfigError: If WeChat config is invalid
            WeChatAPIError: If API call fails
        """
        try:
            token = self.token_service.get_access_token()
        except (WeChatConfigError, WeChatAPIError) as exc:
            logger.error("Failed to get access token: %s", exc)
            raise

        url = f"{self.api_base}/get"
        params = {"access_token": token}

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            logger.error("Failed to get menu: %s", exc)
            raise WeChatAPIError(f"Failed to get menu: {exc}") from exc

        errcode = result.get("errcode")
        if errcode is not None and errcode != 0:
            errmsg = result.get("errmsg", "unknown error")
            logger.error("WeChat API error: %s %s", errcode, errmsg)
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        logger.info("Menu retrieved successfully")
        return result

    def delete_menu(self) -> dict[str, Any]:
        """Delete custom menu.

        Returns:
            API response with errcode and errmsg

        Raises:
            WeChatConfigError: If WeChat config is invalid
            WeChatAPIError: If API call fails
        """
        try:
            token = self.token_service.get_access_token()
        except (WeChatConfigError, WeChatAPIError) as exc:
            logger.error("Failed to get access token: %s", exc)
            raise

        url = f"{self.api_base}/delete"
        params = {"access_token": token}

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            logger.error("Failed to delete menu: %s", exc)
            raise WeChatAPIError(f"Failed to delete menu: {exc}") from exc

        errcode = result.get("errcode", -1)
        errmsg = result.get("errmsg", "unknown error")

        if errcode != 0:
            logger.error("WeChat API error: %s %s", errcode, errmsg)
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        logger.info("Menu deleted successfully")
        return result
