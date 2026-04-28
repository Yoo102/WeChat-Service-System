"""WeChat message send API."""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.message import (
    MessageSendLogResponse,
    MessageSendRequest,
    MessageSendResponse,
)
from app.services.wechat.message_send_service import MessageSendError, MessageSendService

router = APIRouter()
logger = logging.getLogger(__name__)
message_service = MessageSendService()


@router.post("/message/send", response_model=MessageSendResponse)
def send_message(request: MessageSendRequest) -> MessageSendResponse:
    """
    根据 OpenID 列表群发消息

    支持的消息类型：
    - text: 文本消息
    - image: 图片消息
    - voice: 语音消息
    - video: 视频消息
    - mpnews: 图文消息

    注意事项：
    - 接收者 OpenID 列表最多 10000 个
    - 群发消息每天有次数限制
    - 图文消息需要先上传素材
    """
    try:
        # 验证接收者数量
        if len(request.touser) > 10000:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="接收者数量不能超过 10000 个",
            )

        if len(request.touser) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="接收者列表不能为空",
            )

        # 验证消息内容
        if request.msgtype == "text" and not request.text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="文本消息内容不能为空",
            )
        elif request.msgtype == "image" and not request.image:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="图片消息内容不能为空",
            )
        elif request.msgtype == "voice" and not request.voice:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="语音消息内容不能为空",
            )
        elif request.msgtype == "video" and not request.video:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="视频消息内容不能为空",
            )
        elif request.msgtype == "mpnews" and not request.mpnews:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="图文消息内容不能为空",
            )

        result = message_service.send_message(request)
        return result

    except MessageSendError as exc:
        logger.error(f"Message send failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@router.get("/message/logs", response_model=List[MessageSendLogResponse])
def get_message_logs(
    limit: int = Query(50, ge=1, le=100, description="返回数量"),
    offset: int = Query(0, ge=0, description="偏移量"),
) -> List[MessageSendLogResponse]:
    """
    获取群发消息记录列表

    返回最近的群发消息记录，包括发送状态、错误信息等。
    """
    try:
        logs = message_service.get_send_logs(limit=limit, offset=offset)
        return [
            MessageSendLogResponse(
                id=log.id,
                msg_id=log.msg_id,
                msg_data_id=log.msg_data_id,
                msgtype=log.msgtype,
                content=log.content,
                media_id=log.media_id,
                send_count=log.send_count,
                status=log.status,
                errcode=log.errcode,
                errmsg=log.errmsg,
                created_at=log.created_at.isoformat() if log.created_at else "",
            )
            for log in logs
        ]
    except Exception as exc:
        logger.error(f"Failed to get message logs: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取群发记录失败",
        ) from exc
