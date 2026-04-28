import logging

from fastapi import APIRouter, HTTPException, Query, Request, Response, status

from app.services.wechat.message_service import WeChatMessageError, WeChatMessageService
from app.services.wechat.sign_service import verify_signature

router = APIRouter()
logger = logging.getLogger(__name__)
message_service = WeChatMessageService()


@router.get("/callback")
def verify_wechat_callback(
    signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
    echostr: str = Query(...),
) -> Response:
    if not verify_signature(signature=signature, timestamp=timestamp, nonce=nonce):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid WeChat signature",
        )
    return Response(content=echostr, media_type="text/plain")


@router.post("/callback")
async def receive_wechat_callback(
    request: Request,
    signature: str = Query(...),
    timestamp: str = Query(...),
    nonce: str = Query(...),
) -> Response:
    if not verify_signature(signature=signature, timestamp=timestamp, nonce=nonce):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid WeChat signature",
        )

    raw_body = await request.body()
    try:
        message = message_service.parse_message(raw_body)
        reply = message_service.build_response(message)
    except WeChatMessageError as exc:
        logger.warning("Invalid WeChat callback payload: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if not reply:
        return Response(content="success", media_type="text/plain")

    return Response(content=reply, media_type="application/xml")
