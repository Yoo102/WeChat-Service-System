"""WeChat mass message API endpoints."""

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.wechat.mass_message_service import MassMessageService
from app.services.wechat.token_service import WeChatAPIError, WeChatConfigError

router = APIRouter()
logger = logging.getLogger(__name__)
mass_message_service = MassMessageService()


class SendTextToTagRequest(BaseModel):
    """向标签用户发送文本消息请求"""

    content: str


class SendImageToTagRequest(BaseModel):
    """向标签用户发送图片消息请求"""

    media_id: str


class SendNewsToTagRequest(BaseModel):
    """向标签用户发送图文消息请求"""

    media_ids: list[str]


class SendTextToOpenidsRequest(BaseModel):
    """向指定用户发送文本消息请求"""

    openid_list: list[str]
    content: str


@router.post("/mass-messages/text/tag/{tag_id}")
def send_text_to_tag(tag_id: int, request: SendTextToTagRequest) -> dict:
    """
    向指定标签用户发送文本消息

    Args:
        tag_id: 微信标签ID
        request: 发送请求

    Returns:
        发送结果
    """
    try:
        result = mass_message_service.send_text_to_tag(tag_id, request.content)
        return {
            "status": "success",
            "message": "Message sent successfully",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to send message: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during sending message")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/mass-messages/image/tag/{tag_id}")
def send_image_to_tag(tag_id: int, request: SendImageToTagRequest) -> dict:
    """
    向指定标签用户发送图片消息

    Args:
        tag_id: 微信标签ID
        request: 发送请求

    Returns:
        发送结果
    """
    try:
        result = mass_message_service.send_image_to_tag(tag_id, request.media_id)
        return {
            "status": "success",
            "message": "Image sent successfully",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to send image: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during sending image")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/mass-messages/news/tag/{tag_id}")
def send_news_to_tag(tag_id: int, request: SendNewsToTagRequest) -> dict:
    """
    向指定标签用户发送图文消息

    Args:
        tag_id: 微信标签ID
        request: 发送请求

    Returns:
        发送结果
    """
    try:
        result = mass_message_service.send_news_to_tag(tag_id, request.media_ids)
        return {
            "status": "success",
            "message": "News sent successfully",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to send news: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during sending news")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/mass-messages/text/openids")
def send_text_to_openids(request: SendTextToOpenidsRequest) -> dict:
    """
    向指定用户列表发送文本消息

    Args:
        request: 发送请求

    Returns:
        发送结果
    """
    try:
        result = mass_message_service.send_text_to_openids(
            request.openid_list, request.content
        )
        return {
            "status": "success",
            "message": "Message sent successfully",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to send message: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during sending message")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("/mass-messages/{msg_id}/status")
def get_mass_message_status(msg_id: str) -> dict:
    """
    获取群发消息的发送状态

    Args:
        msg_id: 消息ID

    Returns:
        发送状态
    """
    try:
        result = mass_message_service.get_mass_message_status(msg_id)
        return {
            "status": "success",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to get message status: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during getting message status")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc
