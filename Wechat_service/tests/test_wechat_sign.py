from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import build_wechat_signature
from app.main import app


client = TestClient(app)


def test_wechat_verify_callback(monkeypatch) -> None:
    monkeypatch.setattr(settings, "wechat_token", "test-wechat-token")
    timestamp = "1710000000"
    nonce = "123456"
    echostr = "hello-wechat"
    signature = build_wechat_signature(timestamp=timestamp, nonce=nonce)

    response = client.get(
        "/api/v1/wechat/callback",
        params={
            "signature": signature,
            "timestamp": timestamp,
            "nonce": nonce,
            "echostr": echostr,
        },
    )

    assert response.status_code == 200
    assert response.text == echostr


def test_wechat_receive_text_callback(monkeypatch) -> None:
    monkeypatch.setattr(settings, "wechat_token", "test-wechat-token")
    timestamp = "1710000000"
    nonce = "123456"
    signature = build_wechat_signature(timestamp=timestamp, nonce=nonce)
    body = """<xml>
<ToUserName><![CDATA[gh_test]]></ToUserName>
<FromUserName><![CDATA[user_openid]]></FromUserName>
<CreateTime>1710000000</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[你好]]></Content>
<MsgId>1</MsgId>
</xml>"""

    response = client.post(
        "/api/v1/wechat/callback",
        params={
            "signature": signature,
            "timestamp": timestamp,
            "nonce": nonce,
        },
        content=body,
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/xml")
    assert "<Content><![CDATA[已收到：你好]]></Content>" in response.text
    assert "<ToUserName><![CDATA[user_openid]]></ToUserName>" in response.text


def test_wechat_receive_invalid_xml_returns_400(monkeypatch) -> None:
    monkeypatch.setattr(settings, "wechat_token", "test-wechat-token")
    timestamp = "1710000000"
    nonce = "123456"
    signature = build_wechat_signature(timestamp=timestamp, nonce=nonce)

    response = client.post(
        "/api/v1/wechat/callback",
        params={
            "signature": signature,
            "timestamp": timestamp,
            "nonce": nonce,
        },
        content="<xml>",
    )

    assert response.status_code == 400
