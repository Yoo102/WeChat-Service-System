from __future__ import annotations

import json
import logging
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class WeChatMessageError(ValueError):
    """Raised when a WeChat callback payload is invalid."""


@dataclass(slots=True)
class WeChatMessage:
    to_user_name: str
    from_user_name: str
    create_time: str
    msg_type: str
    content: str = ""
    msg_id: str = ""
    event: str = ""
    event_key: str = ""


class WeChatMessageService:
    def __init__(self):
        self.autoreply_rules = self._load_autoreply_rules()

    def _load_autoreply_rules(self) -> dict[str, Any]:
        """从 JSON 文件加载自动回复规则"""
        config_path = Path(__file__).parent.parent.parent.parent / "configs" / "autoreply_rules.json"

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                rules = json.load(f)
                logger.info("Autoreply rules loaded successfully")
                return rules
        except FileNotFoundError:
            logger.warning(f"Autoreply rules file not found: {config_path}")
            return {"subscribe": {"enabled": False}, "default": {"enabled": False}, "keywords": []}
        except json.JSONDecodeError as exc:
            logger.error(f"Failed to parse autoreply rules: {exc}")
            return {"subscribe": {"enabled": False}, "default": {"enabled": False}, "keywords": []}

    def parse_message(self, raw_body: bytes) -> WeChatMessage:
        if not raw_body:
            raise WeChatMessageError("Empty callback body")

        try:
            root = ET.fromstring(raw_body)
        except ET.ParseError as exc:
            raise WeChatMessageError(f"Invalid XML payload: {exc}") from exc

        data = {child.tag: (child.text or "").strip() for child in root}
        return WeChatMessage(
            to_user_name=data.get("ToUserName", ""),
            from_user_name=data.get("FromUserName", ""),
            create_time=data.get("CreateTime", ""),
            msg_type=data.get("MsgType", "").lower(),
            content=data.get("Content", ""),
            msg_id=data.get("MsgId", ""),
            event=data.get("Event", "").lower(),
            event_key=data.get("EventKey", ""),
        )

    def build_response(self, message: WeChatMessage) -> str | None:
        if not message.to_user_name or not message.from_user_name or not message.msg_type:
            raise WeChatMessageError("Missing required WeChat message fields")

        if message.msg_type == "event":
            return self._handle_event(message)

        if message.msg_type == "text":
            content = message.content.strip()
            if not content:
                return self._build_text_reply(message, "收到空消息")

            # 检查关键词匹配
            keyword_reply = self._match_keyword(content)
            if keyword_reply:
                return self._build_text_reply(message, keyword_reply)

            # 使用默认回复
            default_rule = self.autoreply_rules.get("default", {})
            if default_rule.get("enabled", False):
                return self._build_text_reply(message, default_rule.get("message", "已收到您的消息"))

            return self._build_text_reply(message, f"已收到：{content}")

        return self._build_text_reply(message, f"暂不支持 {message.msg_type} 类型消息")

    def _match_keyword(self, content: str) -> str | None:
        """匹配关键词并返回回复内容"""
        keywords_rules = self.autoreply_rules.get("keywords", [])

        for rule in keywords_rules:
            if not rule.get("enabled", False):
                continue

            keywords = rule.get("keywords", [])
            for keyword in keywords:
                if keyword.lower() in content.lower():
                    return rule.get("message", "")

        return None

    def _handle_event(self, message: WeChatMessage) -> str:
        if message.event == "subscribe":
            # 从配置文件读取关注欢迎语
            subscribe_rule = self.autoreply_rules.get("subscribe", {})
            if subscribe_rule.get("enabled", False):
                welcome_msg = subscribe_rule.get("message", "欢迎关注")
                return self._build_text_reply(message, welcome_msg)
            return self._build_text_reply(message, "欢迎关注")

        if message.event == "click":
            if message.event_key:
                return self._build_text_reply(message, f"菜单事件：{message.event_key}")
            return self._build_text_reply(message, "菜单事件已收到")

        return self._build_text_reply(message, f"事件 {message.event or 'unknown'} 已收到")

    def _build_text_reply(self, message: WeChatMessage, content: str) -> str:
        xml = ET.Element("xml")
        ET.SubElement(xml, "ToUserName").text = f"<![CDATA[{message.from_user_name}]]>"
        ET.SubElement(xml, "FromUserName").text = f"<![CDATA[{message.to_user_name}]]>"
        ET.SubElement(xml, "CreateTime").text = str(int(time.time()))
        ET.SubElement(xml, "MsgType").text = "<![CDATA[text]]>"
        ET.SubElement(xml, "Content").text = f"<![CDATA[{content}]]>"

        response = ET.tostring(xml, encoding="unicode")
        return response.replace("&lt;![CDATA[", "<![CDATA[").replace("]]&gt;", "]]>")
