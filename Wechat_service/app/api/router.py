from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.system import router as system_router
from app.api.v1.wechat_autoreply import router as wechat_autoreply_router
from app.api.v1.wechat_callback import router as wechat_callback_router
from app.api.v1.wechat_followers import router as wechat_followers_router
from app.api.v1.wechat_mass_messages import router as wechat_mass_messages_router
from app.api.v1.wechat_menu import router as wechat_menu_router
from app.api.v1.wechat_message import router as wechat_message_router
from app.api.v1.wechat_tags import router as wechat_tags_router

api_router = APIRouter()
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(system_router, prefix="/system", tags=["system"])
api_router.include_router(wechat_callback_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_menu_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_followers_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_message_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_autoreply_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_tags_router, prefix="/wechat", tags=["wechat"])
api_router.include_router(wechat_mass_messages_router, prefix="/wechat", tags=["wechat"])
