"""WeChat custom menu API endpoints."""

from fastapi import APIRouter, HTTPException, status

from app.schemas.wechat import MenuCreate, MenuResponse
from app.services.wechat.menu_service import MenuService
from app.services.wechat.token_service import WeChatAPIError, WeChatConfigError

router = APIRouter()


@router.post("/menu", response_model=MenuResponse, status_code=status.HTTP_200_OK)
def create_menu(menu_config: MenuCreate) -> dict:
    """创建自定义菜单

    Args:
        menu_config: 菜单配置

    Returns:
        创建结果

    Raises:
        HTTPException: 配置错误或 API 调用失败
    """
    try:
        service = MenuService()
        result = service.create_menu(menu_config)
        return result
    except WeChatConfigError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.get("/menu")
def get_menu() -> dict:
    """获取当前自定义菜单配置

    Returns:
        菜单配置

    Raises:
        HTTPException: 配置错误或 API 调用失败
    """
    try:
        service = MenuService()
        result = service.get_menu()
        return result
    except WeChatConfigError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.delete("/menu", response_model=MenuResponse, status_code=status.HTTP_200_OK)
def delete_menu() -> dict:
    """删除自定义菜单

    Returns:
        删除结果

    Raises:
        HTTPException: 配置错误或 API 调用失败
    """
    try:
        service = MenuService()
        result = service.delete_menu()
        return result
    except WeChatConfigError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except WeChatAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
