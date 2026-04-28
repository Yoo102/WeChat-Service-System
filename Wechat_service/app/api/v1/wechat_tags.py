"""WeChat tags API endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.services.wechat.tag_service import TagService
from app.services.wechat.token_service import WeChatAPIError, WeChatConfigError

router = APIRouter()
logger = logging.getLogger(__name__)
tag_service = TagService()


class CreateTagRequest(BaseModel):
    """创建标签请求"""

    name: str


class UpdateTagRequest(BaseModel):
    """编辑标签请求"""

    name: str


class BatchTaggingRequest(BaseModel):
    """批量打标签请求"""

    openid_list: list[str]


@router.post("/tags")
def create_tag(request: CreateTagRequest, db: Session = Depends(get_db_session)) -> dict:
    """
    创建标签

    Args:
        request: 创建标签请求

    Returns:
        创建结果
    """
    try:
        result = tag_service.create_tag(db, request.name)
        return {
            "status": "success",
            "message": "Tag created successfully",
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
            detail=f"Failed to create tag: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during tag creation")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.put("/tags/{tag_id}")
def update_tag(
    tag_id: int, request: UpdateTagRequest, db: Session = Depends(get_db_session)
) -> dict:
    """
    编辑标签

    Args:
        tag_id: 微信标签ID
        request: 编辑标签请求

    Returns:
        编辑结果
    """
    try:
        result = tag_service.update_tag(db, tag_id, request.name)
        return {
            "status": "success",
            "message": "Tag updated successfully",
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
            detail=f"Failed to update tag: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during tag update")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, db: Session = Depends(get_db_session)) -> dict:
    """
    删除标签

    Args:
        tag_id: 微信标签ID

    Returns:
        删除结果
    """
    try:
        result = tag_service.delete_tag(db, tag_id)
        return {
            "status": "success",
            "message": "Tag deleted successfully",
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
            detail=f"Failed to delete tag: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during tag deletion")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("/tags")
def get_tags(db: Session = Depends(get_db_session)) -> dict:
    """
    获取所有标签列表

    Returns:
        标签列表
    """
    try:
        tags = tag_service.get_tags(db)
        return {
            "status": "success",
            "data": {"tags": tags},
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
            detail=f"Failed to get tags: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during getting tags")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.post("/tags/{tag_id}/users")
def batch_tagging(
    tag_id: int, request: BatchTaggingRequest
) -> dict:
    """
    批量为用户打标签

    Args:
        tag_id: 微信标签ID
        request: 批量打标签请求

    Returns:
        操作结果
    """
    try:
        result = tag_service.batch_tagging(request.openid_list, tag_id)
        return {
            "status": "success",
            "message": "Users tagged successfully",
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
            detail=f"Failed to tag users: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during batch tagging")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.delete("/tags/{tag_id}/users/{openid}")
def untag_user(tag_id: int, openid: str) -> dict:
    """
    删除用户标签

    Args:
        tag_id: 微信标签ID
        openid: 用户OpenID

    Returns:
        操作结果
    """
    try:
        result = tag_service.batch_untagging([openid], tag_id)
        return {
            "status": "success",
            "message": "User untagged successfully",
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
            detail=f"Failed to untag user: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during untagging")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("/tags/{tag_id}/users")
def get_tag_users(tag_id: int) -> dict:
    """
    获取标签下的用户列表

    Args:
        tag_id: 微信标签ID

    Returns:
        用户列表
    """
    try:
        result = tag_service.get_tag_users(tag_id)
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
            detail=f"Failed to get tag users: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during getting tag users")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc
