"""WeChat followers API endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.services.wechat.follower_service import FollowerService
from app.services.wechat.token_service import WeChatAPIError, WeChatConfigError

router = APIRouter()
logger = logging.getLogger(__name__)
follower_service = FollowerService()


@router.post("/followers/sync")
def sync_followers(db: Session = Depends(get_db_session)) -> dict:
    """
    同步微信关注用户列表到数据库

    从微信服务器获取所有关注用户，并保存到数据库。
    会自动处理分页，获取所有用户信息。

    Returns:
        同步结果统计
    """
    try:
        result = follower_service.sync_followers_to_db(db)
        return {
            "status": "success",
            "message": "Followers synced successfully",
            "data": result,
        }
    except WeChatConfigError as exc:
        logger.error(f"WeChat config error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        logger.error(f"WeChat API error: {exc}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Failed to sync followers: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during follower sync")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        ) from exc


@router.get("/followers")
def get_followers(
    page: int = 1,
    page_size: int = 20,
    subscribe: int | None = None,
    db: Session = Depends(get_db_session),
) -> dict:
    """
    查询数据库中的关注用户列表

    Args:
        page: 页码，从1开始
        page_size: 每页数量，默认20
        subscribe: 过滤条件，0=未关注，1=已关注，不传则查询全部

    Returns:
        用户列表和分页信息
    """
    from app.models.follower import WeChatFollower

    # 构建查询
    query = db.query(WeChatFollower)

    if subscribe is not None:
        query = query.filter(WeChatFollower.subscribe == subscribe)

    # 查询总数
    total = query.count()

    # 分页查询
    offset = (page - 1) * page_size
    followers = query.order_by(WeChatFollower.created_at.desc()).offset(offset).limit(page_size).all()

    # 转换为字典
    followers_data = [
        {
            "id": f.id,
            "openid": f.openid,
            "subscribe": f.subscribe,
            "nickname": f.nickname,
            "sex": f.sex,
            "language": f.language,
            "city": f.city,
            "province": f.province,
            "country": f.country,
            "headimgurl": f.headimgurl,
            "subscribe_time": f.subscribe_time,
            "unionid": f.unionid,
            "remark": f.remark,
            "groupid": f.groupid,
            "subscribe_scene": f.subscribe_scene,
            "qr_scene": f.qr_scene,
            "qr_scene_str": f.qr_scene_str,
            "created_at": f.created_at.isoformat() if f.created_at else None,
            "updated_at": f.updated_at.isoformat() if f.updated_at else None,
        }
        for f in followers
    ]

    return {
        "status": "success",
        "data": {
            "followers": followers_data,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size,
            },
        },
    }


@router.get("/followers/{openid}")
def get_follower_by_openid(openid: str, db: Session = Depends(get_db_session)) -> dict:
    """
    根据OpenID查询单个用户信息

    Args:
        openid: 用户OpenID

    Returns:
        用户详细信息
    """
    from app.models.follower import WeChatFollower

    follower = db.query(WeChatFollower).filter(WeChatFollower.openid == openid).first()

    if not follower:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Follower with openid {openid} not found",
        )

    return {
        "status": "success",
        "data": {
            "id": follower.id,
            "openid": follower.openid,
            "subscribe": follower.subscribe,
            "nickname": follower.nickname,
            "sex": follower.sex,
            "language": follower.language,
            "city": follower.city,
            "province": follower.province,
            "country": follower.country,
            "headimgurl": follower.headimgurl,
            "subscribe_time": follower.subscribe_time,
            "unionid": follower.unionid,
            "remark": follower.remark,
            "groupid": follower.groupid,
            "tagid_list": follower.tagid_list,
            "subscribe_scene": follower.subscribe_scene,
            "qr_scene": follower.qr_scene,
            "qr_scene_str": follower.qr_scene_str,
            "created_at": follower.created_at.isoformat() if follower.created_at else None,
            "updated_at": follower.updated_at.isoformat() if follower.updated_at else None,
        },
    }
