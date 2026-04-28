from __future__ import annotations

import json
import logging
import time
from typing import Any

import httpx
from redis.exceptions import RedisError

from app.core.cache import get_redis_client
from app.core.config import settings

logger = logging.getLogger(__name__)


class WeChatConfigError(RuntimeError):
    """Raised when required WeChat configuration is missing."""


class WeChatAPIError(RuntimeError):
    """Raised when WeChat API calls fail."""


class TokenService:
    """Fetch and cache WeChat access_token in Redis."""

    redis_key = "wechat:access_token"
    refresh_buffer_seconds = 300

    def get_access_token(self, force_refresh: bool = False) -> str:
        self._validate_config()

        if not force_refresh:
            cached_token = self._get_cached_token()
            if cached_token:
                return cached_token

        token, expires_in = self._fetch_from_wechat()
        self._cache_token(token=token, expires_in=expires_in)
        return token

    def _fetch_from_wechat(self) -> tuple[str, int]:
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": settings.wechat_app_id,
            "secret": settings.wechat_app_secret,
        }

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to request WeChat API: {exc}") from exc

        if "access_token" not in payload:
            errcode = payload.get("errcode", "unknown")
            errmsg = payload.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat token request failed: {errcode} {errmsg}")

        return payload["access_token"], int(payload.get("expires_in", 7200))

    def _get_cached_token(self) -> str | None:
        try:
            redis_client = get_redis_client()
            cached_raw = redis_client.get(self.redis_key)
        except RedisError as exc:
            logger.warning("Redis unavailable while reading WeChat token cache: %s", exc)
            return None

        if not cached_raw:
            return None

        if isinstance(cached_raw, bytes):
            cached_raw = cached_raw.decode("utf-8")

        try:
            payload = json.loads(cached_raw)
        except json.JSONDecodeError:
            try:
                redis_client.delete(self.redis_key)
            except RedisError:
                logger.warning("Redis unavailable while deleting invalid WeChat token cache")
            return None

        expires_at = payload.get("expires_at", 0)
        if expires_at <= int(time.time()):
            try:
                redis_client.delete(self.redis_key)
            except RedisError:
                logger.warning("Redis unavailable while deleting expired WeChat token cache")
            return None

        return payload.get("access_token")

    def _cache_token(self, token: str, expires_in: int) -> None:
        ttl = max(expires_in - self.refresh_buffer_seconds, 60)
        payload: dict[str, Any] = {
            "access_token": token,
            "expires_at": int(time.time()) + ttl,
        }
        try:
            redis_client = get_redis_client()
            redis_client.setex(self.redis_key, ttl, json.dumps(payload))
        except RedisError as exc:
            logger.warning("Redis unavailable while caching WeChat token: %s", exc)

    def _validate_config(self) -> None:
        invalid_values = {"", "change-me-app-id", "change-me-app-secret"}
        if settings.wechat_app_id in invalid_values or settings.wechat_app_secret in invalid_values:
            raise WeChatConfigError(
                "WECHAT_APP_ID / WECHAT_APP_SECRET is not configured correctly"
            )
