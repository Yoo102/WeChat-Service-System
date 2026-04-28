"""WeChat message send service."""

import json
import logging
from typing import Any, Dict, List

import httpx

from app.core.database import get_session_factory
from app.models.message_log import MessageSendLog
from app.schemas.message import MessageSendRequest, MessageSendResponse
from app.services.wechat.token_service import TokenService

logger = logging.getLogger(__name__)


class MessageSendError(RuntimeError):
    """Raised when message send fails."""


class MessageSendService:
    """群发消息服务"""

    def __init__(self):
        self.token_service = TokenService()

    def send_message(self, request: MessageSendRequest) -> MessageSendResponse:
        """
        根据 OpenID 列表群发消息

        Args:
            request: 群发消息请求

        Returns:
            MessageSendResponse: 群发响应

        Raises:
            MessageSendError: 群发失败时抛出
        """
        # 获取 access_token
        access_token = self.token_service.get_access_token()

        # 构建请求数据
        send_data = self._build_send_data(request)

        # 调用微信 API
        url = f"https://api.weixin.qq.com/cgi-bin/message/mass/send?access_token={access_token}"

        try:
            response = httpx.post(url, json=send_data, timeout=30.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            logger.error(f"Failed to send message: {exc}")
            raise MessageSendError(f"Failed to send message: {exc}") from exc

        # 解析响应
        errcode = result.get("errcode", -1)
        errmsg = result.get("errmsg", "unknown error")

        if errcode != 0:
            logger.warning(f"WeChat message send failed: {errcode} {errmsg}")

        response_data = MessageSendResponse(
            errcode=errcode,
            errmsg=errmsg,
            msg_id=result.get("msg_id"),
            msg_data_id=result.get("msg_data_id"),
        )

        # 保存发送记录到数据库
        self._save_send_log(request, response_data)

        if errcode != 0:
            raise MessageSendError(f"WeChat API error: {errcode} {errmsg}")

        return response_data

    def _build_send_data(self, request: MessageSendRequest) -> Dict[str, Any]:
        """构建发送数据"""
        data: Dict[str, Any] = {
            "touser": request.touser,
            "msgtype": request.msgtype,
            "send_ignore_reprint": request.send_ignore_reprint,
        }

        # 根据消息类型添加对应内容
        if request.msgtype == "text" and request.text:
            data["text"] = {"content": request.text.content}
        elif request.msgtype == "image" and request.image:
            data["image"] = {"media_id": request.image.media_id}
        elif request.msgtype == "voice" and request.voice:
            data["voice"] = {"media_id": request.voice.media_id}
        elif request.msgtype == "video" and request.video:
            data["video"] = {"media_id": request.video.media_id}
        elif request.msgtype == "mpnews" and request.mpnews:
            data["mpnews"] = {
                "articles": [article.model_dump() for article in request.mpnews.articles]
            }

        return data

    def _save_send_log(
        self, request: MessageSendRequest, response: MessageSendResponse
    ) -> None:
        """保存发送记录到数据库"""
        SessionFactory = get_session_factory()
        session = SessionFactory()
        try:

            # 提取消息内容
            content = None
            media_id = None

            if request.msgtype == "text" and request.text:
                content = request.text.content
            elif request.msgtype in ["image", "voice", "video"]:
                media = getattr(request, request.msgtype, None)
                if media:
                    media_id = media.media_id
            elif request.msgtype == "mpnews" and request.mpnews:
                content = json.dumps(
                    [article.model_dump() for article in request.mpnews.articles],
                    ensure_ascii=False,
                )

            log = MessageSendLog(
                msg_id=str(response.msg_id) if response.msg_id else None,
                msg_data_id=str(response.msg_data_id) if response.msg_data_id else None,
                msgtype=request.msgtype,
                content=content,
                media_id=media_id,
                touser=json.dumps(request.touser, ensure_ascii=False),
                send_count=len(request.touser),
                status="success" if response.errcode == 0 else "failed",
                errcode=response.errcode,
                errmsg=response.errmsg,
                send_ignore_reprint=bool(request.send_ignore_reprint),
            )

            session.add(log)
            session.commit()
            logger.info(f"Message send log saved: {log.id}")

        except Exception as exc:
            logger.error(f"Failed to save message send log: {exc}")
            session.rollback()
        finally:
            session.close()

    def get_send_logs(self, limit: int = 50, offset: int = 0) -> List[MessageSendLog]:
        """
        获取群发记录列表

        Args:
            limit: 返回数量
            offset: 偏移量

        Returns:
            List[MessageSendLog]: 群发记录列表
        """
        SessionFactory = get_session_factory()
        session = SessionFactory()
        try:
            logs = (
                session.query(MessageSendLog)
                .order_by(MessageSendLog.created_at.desc())
                .limit(limit)
                .offset(offset)
                .all()
            )
            return logs
        finally:
            session.close()
