from app.core.config import settings
from app.core.security import build_wechat_signature


def verify_signature(signature: str, timestamp: str, nonce: str) -> bool:
    if not settings.wechat_token:
        return False
    expected = build_wechat_signature(timestamp=timestamp, nonce=nonce)
    return expected == signature
