import json

from redis.exceptions import ConnectionError as RedisConnectionError

from app.core.config import settings
from app.services.wechat.token_service import TokenService, WeChatConfigError


class FakeRedis:
    def __init__(self) -> None:
        self.store: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self.store.get(key)

    def setex(self, key: str, ttl: int, value: str) -> None:
        self.store[key] = value

    def delete(self, key: str) -> None:
        self.store.pop(key, None)


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self.payload


def test_get_access_token_uses_cache(monkeypatch) -> None:
    fake_redis = FakeRedis()
    fake_redis.store["wechat:access_token"] = json.dumps(
        {"access_token": "cached-token", "expires_at": 9999999999}
    )
    monkeypatch.setattr(settings, "wechat_app_id", "wx-test-app-id")
    monkeypatch.setattr(settings, "wechat_app_secret", "wx-test-secret")

    monkeypatch.setattr(
        "app.services.wechat.token_service.get_redis_client",
        lambda: fake_redis,
    )

    token = TokenService().get_access_token()

    assert token == "cached-token"


def test_get_access_token_fetches_and_caches(monkeypatch) -> None:
    fake_redis = FakeRedis()
    monkeypatch.setattr(settings, "wechat_app_id", "wx-test-app-id")
    monkeypatch.setattr(settings, "wechat_app_secret", "wx-test-secret")

    monkeypatch.setattr(
        "app.services.wechat.token_service.get_redis_client",
        lambda: fake_redis,
    )
    monkeypatch.setattr(
        "app.services.wechat.token_service.httpx.get",
        lambda *args, **kwargs: FakeResponse(
            {"access_token": "fresh-token", "expires_in": 7200}
        ),
    )

    token = TokenService().get_access_token()

    assert token == "fresh-token"
    assert "wechat:access_token" in fake_redis.store


def test_get_access_token_fetches_when_redis_unavailable(monkeypatch) -> None:
    monkeypatch.setattr(settings, "wechat_app_id", "wx-test-app-id")
    monkeypatch.setattr(settings, "wechat_app_secret", "wx-test-secret")
    monkeypatch.setattr(
        "app.services.wechat.token_service.get_redis_client",
        lambda: (_ for _ in ()).throw(RedisConnectionError("redis down")),
    )
    monkeypatch.setattr(
        "app.services.wechat.token_service.httpx.get",
        lambda *args, **kwargs: FakeResponse(
            {"access_token": "fresh-token", "expires_in": 7200}
        ),
    )

    token = TokenService().get_access_token()

    assert token == "fresh-token"


def test_get_access_token_requires_valid_config(monkeypatch) -> None:
    monkeypatch.setattr(settings, "wechat_app_id", "change-me-app-id")
    monkeypatch.setattr(settings, "wechat_app_secret", "change-me-app-secret")

    try:
        TokenService().get_access_token()
    except WeChatConfigError as exc:
        assert "WECHAT_APP_ID / WECHAT_APP_SECRET" in str(exc)
    else:
        raise AssertionError("Expected WeChatConfigError")
