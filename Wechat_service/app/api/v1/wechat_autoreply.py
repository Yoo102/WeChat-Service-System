"""WeChat auto reply API endpoints."""

import logging

from fastapi import APIRouter, HTTPException, status

from app.schemas.autoreply import AutoReplyInfoResponse
from app.services.wechat.autoreply_service import AutoReplyService
from app.services.wechat.token_service import WeChatAPIError, WeChatConfigError

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/autoreply", response_model=AutoReplyInfoResponse)
def get_autoreply_info() -> dict:
    """
    获取公众号当前使用的自动回复规则

    包括：
    - 关注后自动回复
    - 消息自动回复
    - 关键词自动回复

    Returns:
        自动回复规则配置信息

    Raises:
        HTTPException: 配置错误或API调用失败
    """
    try:
        service = AutoReplyService()
        result = service.get_autoreply_info()
        return result
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
