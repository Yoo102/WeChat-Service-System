"""WeChat tag service for managing tags."""

from __future__ import annotations

import logging
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.models.tag import WeChatTag
from app.services.wechat.token_service import TokenService, WeChatAPIError

logger = logging.getLogger(__name__)


class TagService:
    """微信公众号标签管理服务"""

    def __init__(self):
        self.token_service = TokenService()

    def create_tag(self, db: Session, name: str) -> dict[str, Any]:
        """
        创建标签

        Args:
            db: 数据库会话
            name: 标签名称

        Returns:
            包含标签ID的字典
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/create"
        params = {"access_token": access_token}
        payload = {"name": name}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to create tag: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        tag_id = result.get("id")
        if not tag_id:
            raise WeChatAPIError("No tag ID returned from WeChat API")

        # 保存到数据库
        tag = WeChatTag(tag_id=tag_id, name=name, count=0)
        db.add(tag)
        db.commit()

        logger.info(f"Created tag: {name} (tag_id={tag_id})")
        return {"tag_id": tag_id, "name": name}

    def update_tag(self, db: Session, tag_id: int, name: str) -> dict[str, Any]:
        """
        编辑标签

        Args:
            db: 数据库会话
            tag_id: 微信标签ID
            name: 新的标签名称

        Returns:
            更新结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/update"
        params = {"access_token": access_token}
        payload = {"id": tag_id, "name": name}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to update tag: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        # 更新数据库
        tag = db.query(WeChatTag).filter(WeChatTag.tag_id == tag_id).first()
        if tag:
            tag.name = name
            db.commit()

        logger.info(f"Updated tag: {tag_id} -> {name}")
        return {"tag_id": tag_id, "name": name}

    def delete_tag(self, db: Session, tag_id: int) -> dict[str, Any]:
        """
        删除标签

        Args:
            db: 数据库会话
            tag_id: 微信标签ID

        Returns:
            删除结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/delete"
        params = {"access_token": access_token}
        payload = {"id": tag_id}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to delete tag: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        # 从数据库删除
        tag = db.query(WeChatTag).filter(WeChatTag.tag_id == tag_id).first()
        if tag:
            db.delete(tag)
            db.commit()

        logger.info(f"Deleted tag: {tag_id}")
        return {"tag_id": tag_id}

    def get_tags(self, db: Session) -> list[dict[str, Any]]:
        """
        获取所有标签列表

        Args:
            db: 数据库会话

        Returns:
            标签列表
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/get"
        params = {"access_token": access_token}

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to get tags: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        tags = result.get("taglist", [])

        # 同步到数据库
        for tag_info in tags:
            tag_id = tag_info.get("id")
            name = tag_info.get("name")
            count = tag_info.get("count", 0)

            tag = db.query(WeChatTag).filter(WeChatTag.tag_id == tag_id).first()
            if tag:
                tag.name = name
                tag.count = count
            else:
                tag = WeChatTag(tag_id=tag_id, name=name, count=count)
                db.add(tag)

        db.commit()

        return [
            {"tag_id": t.get("id"), "name": t.get("name"), "count": t.get("count")}
            for t in tags
        ]

    def batch_tagging(
        self, openid_list: list[str], tag_id: int
    ) -> dict[str, Any]:
        """
        批量为用户打标签

        Args:
            openid_list: 用户OpenID列表
            tag_id: 微信标签ID

        Returns:
            操作结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/members/batchtagging"
        params = {"access_token": access_token}
        payload = {"openid_list": openid_list, "tagid": tag_id}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to batch tag users: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        logger.info(f"Batch tagged {len(openid_list)} users with tag {tag_id}")
        return {"tag_id": tag_id, "count": len(openid_list)}

    def batch_untagging(
        self, openid_list: list[str], tag_id: int
    ) -> dict[str, Any]:
        """
        批量删除用户标签

        Args:
            openid_list: 用户OpenID列表
            tag_id: 微信标签ID

        Returns:
            操作结果
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/tags/members/batchuntagging"
        params = {"access_token": access_token}
        payload = {"openid_list": openid_list, "tagid": tag_id}

        try:
            response = httpx.post(url, params=params, json=payload, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to batch untag users: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        logger.info(f"Batch untagged {len(openid_list)} users from tag {tag_id}")
        return {"tag_id": tag_id, "count": len(openid_list)}

    def get_tag_users(self, tag_id: int, next_openid: str | None = None) -> dict[str, Any]:
        """
        获取标签下的用户列表

        Args:
            tag_id: 微信标签ID
            next_openid: 分页参数

        Returns:
            用户列表
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/user/tag/get"
        params = {"access_token": access_token, "tagid": tag_id}

        if next_openid:
            params["next_openid"] = next_openid

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to get tag users: {exc}") from exc

        if "errcode" in result and result["errcode"] != 0:
            errcode = result.get("errcode", "unknown")
            errmsg = result.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        return result
