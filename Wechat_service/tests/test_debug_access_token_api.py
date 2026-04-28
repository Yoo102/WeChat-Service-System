from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.services.wechat.token_service import WeChatConfigError


client = TestClient(app)


def test_debug_access_token_api_disabled(monkeypatch) -> None:
    monkeypatch.setattr(settings, "enable_debug_api", False)

    response = client.get("/api/v1/system/access-token")

    assert response.status_code == 403


def test_debug_access_token_api_enabled(monkeypatch) -> None:
    monkeypatch.setattr(settings, "enable_debug_api", True)
    monkeypatch.setattr(
        "app.api.v1.system.TokenService.get_access_token",
        lambda self, force_refresh=False: "debug-token",
    )

    response = client.get("/api/v1/system/access-token", params={"force_refresh": True})

    assert response.status_code == 200
    assert response.json()["access_token"] == "debug-token"
    assert response.json()["force_refresh"] is True


def test_debug_access_token_api_invalid_config(monkeypatch) -> None:
    monkeypatch.setattr(settings, "enable_debug_api", True)
    monkeypatch.setattr(
        "app.api.v1.system.TokenService.get_access_token",
        lambda self, force_refresh=False: (_ for _ in ()).throw(
            WeChatConfigError("WECHAT_APP_ID / WECHAT_APP_SECRET is not configured correctly")
        ),
    )

    response = client.get("/api/v1/system/access-token")

    assert response.status_code == 503
    assert "WECHAT_APP_ID / WECHAT_APP_SECRET" in response.json()["detail"]
