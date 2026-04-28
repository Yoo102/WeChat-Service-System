from hashlib import sha1

from app.core.config import settings


def sha1_hex(value: str) -> str:
    return sha1(value.encode("utf-8")).hexdigest()


def build_wechat_signature(timestamp: str, nonce: str) -> str:
    if not settings.wechat_token:
        raise RuntimeError("WECHAT_TOKEN is not configured")
    parts = sorted([settings.wechat_token, timestamp, nonce])
    return sha1_hex("".join(parts))
