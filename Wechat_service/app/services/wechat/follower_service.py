"""WeChat follower service for fetching and managing followers."""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx
from sqlalchemy.orm import Session

from app.models.follower import WeChatFollower
from app.services.wechat.token_service import TokenService, WeChatAPIError

logger = logging.getLogger(__name__)


class FollowerService:
    """获取和管理微信公众号关注用户"""

    def __init__(self):
        self.token_service = TokenService()

    def fetch_followers_from_wechat(
        self, next_openid: str | None = None
    ) -> dict[str, Any]:
        """
        从微信服务器获取关注用户列表

        Args:
            next_openid: 上一批最后一个OpenID，用于分页

        Returns:
            包含用户列表和下一页OpenID的字典
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/user/get"
        params = {"access_token": access_token}

        if next_openid:
            params["next_openid"] = next_openid

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to fetch followers: {exc}") from exc

        if "errcode" in payload and payload["errcode"] != 0:
            errcode = payload.get("errcode", "unknown")
            errmsg = payload.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        return payload

    def fetch_user_info(self, openid: str) -> dict[str, Any]:
        """
        获取单个用户详细信息

        Args:
            openid: 用户OpenID

        Returns:
            用户详细信息字典
        """
        access_token = self.token_service.get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/user/info"
        params = {"access_token": access_token, "openid": openid, "lang": "zh_CN"}

        try:
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            payload = response.json()
        except httpx.HTTPError as exc:
            raise WeChatAPIError(f"Failed to fetch user info: {exc}") from exc

        if "errcode" in payload and payload["errcode"] != 0:
            errcode = payload.get("errcode", "unknown")
            errmsg = payload.get("errmsg", "unknown error")
            raise WeChatAPIError(f"WeChat API error: {errcode} {errmsg}")

        return payload

    def sync_followers_to_db(self, db: Session) -> dict[str, Any]:
        """
        同步所有关注用户到数据库

        Args:
            db: 数据库会话

        Returns:
            同步结果统计
        """
        total_count = 0
        new_count = 0
        updated_count = 0
        unsubscribed_count = 0
        next_openid = None
        synced_openids = set()

        logger.info("Starting to sync followers from WeChat...")

        while True:
            # 获取关注用户列表
            result = self.fetch_followers_from_wechat(next_openid)
            total_count = result.get("total", 0)
            count = result.get("count", 0)
            data = result.get("data", {})
            openid_list = data.get("openid", [])
            next_openid = result.get("next_openid")

            logger.info(
                f"Fetched {count} followers, next_openid: {next_openid or 'None'}"
            )

            # 批量获取用户详细信息并存储
            for openid in openid_list:
                try:
                    user_info = self.fetch_user_info(openid)
                    is_new = self._save_follower(db, user_info)
                    synced_openids.add(openid)
                    if is_new:
                        new_count += 1
                    else:
                        updated_count += 1
                except WeChatAPIError as exc:
                    logger.warning(f"Failed to fetch user info for {openid}: {exc}")
                    continue

            # 提交批次
            db.commit()

            # 如果没有下一页，退出循环
            if not next_openid:
                break

        # 处理已取消关注的用户：将数据库中不在本次同步列表中的用户标记为未关注
        unsubscribed_followers = db.query(WeChatFollower).filter(
            WeChatFollower.subscribe == 1,
            ~WeChatFollower.openid.in_(synced_openids) if synced_openids else True
        ).all()

        for follower in unsubscribed_followers:
            follower.subscribe = 0
            unsubscribed_count += 1

        db.commit()

        logger.info(
            f"Sync completed: total={total_count}, new={new_count}, updated={updated_count}, unsubscribed={unsubscribed_count}"
        )

        return {
            "total": total_count,
            "new": new_count,
            "updated": updated_count,
            "unsubscribed": unsubscribed_count,
        }

    def _save_follower(self, db: Session, user_info: dict[str, Any]) -> bool:
        """
        保存或更新关注用户信息

        Args:
            db: 数据库会话
            user_info: 用户信息字典

        Returns:
            是否为新用户
        """
        openid = user_info.get("openid")
        if not openid:
            return False

        # 查询是否已存在
        follower = db.query(WeChatFollower).filter(WeChatFollower.openid == openid).first()

        # 处理标签列表
        tagid_list = user_info.get("tagid_list", [])
        tagid_list_json = json.dumps(tagid_list) if tagid_list else None

        if follower:
            # 更新现有用户
            follower.subscribe = user_info.get("subscribe", 1)
            follower.nickname = user_info.get("nickname")
            follower.sex = user_info.get("sex")
            follower.language = user_info.get("language")
            follower.city = user_info.get("city")
            follower.province = user_info.get("province")
            follower.country = user_info.get("country")
            follower.headimgurl = user_info.get("headimgurl")
            follower.subscribe_time = user_info.get("subscribe_time")
            follower.unionid = user_info.get("unionid")
            follower.remark = user_info.get("remark")
            follower.groupid = user_info.get("groupid")
            follower.tagid_list = tagid_list_json
            follower.subscribe_scene = user_info.get("subscribe_scene")
            follower.qr_scene = user_info.get("qr_scene")
            follower.qr_scene_str = user_info.get("qr_scene_str")
            return False
        else:
            # 创建新用户
            follower = WeChatFollower(
                openid=openid,
                subscribe=user_info.get("subscribe", 1),
                nickname=user_info.get("nickname"),
                sex=user_info.get("sex"),
                language=user_info.get("language"),
                city=user_info.get("city"),
                province=user_info.get("province"),
                country=user_info.get("country"),
                headimgurl=user_info.get("headimgurl"),
                subscribe_time=user_info.get("subscribe_time"),
                unionid=user_info.get("unionid"),
                remark=user_info.get("remark"),
                groupid=user_info.get("groupid"),
                tagid_list=tagid_list_json,
                subscribe_scene=user_info.get("subscribe_scene"),
                qr_scene=user_info.get("qr_scene"),
                qr_scene_str=user_info.get("qr_scene_str"),
            )
            db.add(follower)
            return True
