import fnmatch
import httpx
import os
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import User, ProtectedRoute
from schemas import RouteCreate, RouteUpdate, RouteResponse, RouteDiscoverResponse
from auth import get_admin_user

router = APIRouter(prefix="/api/gateway", tags=["网关管理"])

# 后端服务地址 - 从环境变量读取
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")


def match_path(pattern: str, path: str) -> bool:
    """路径匹配，支持精确匹配和通配符匹配
    例如:
      /api/v1/users 精确匹配 /api/v1/users
      /api/v1/* 匹配 /api/v1/users, /api/v1/orders 等
      /api/** 匹配 /api/下的所有子路径
    """
    # 去掉查询参数
    path = path.split('?')[0]

    # 精确匹配
    if pattern == path:
        return True

    # 通配符匹配: /api/v1/* 匹配单层, /api/v1/** 匹配多层
    if '**' in pattern:
        prefix = pattern.replace('/**', '')
        return path == prefix or path.startswith(prefix + '/')

    if '*' in pattern:
        return fnmatch.fnmatch(path, pattern)

    return False


def find_matching_route(db: Session, path: str, method: str):
    """查找匹配的路由规则"""
    routes = db.query(ProtectedRoute).filter(
        ProtectedRoute.is_active == True
    ).all()

    for route in routes:
        # 检查方法匹配
        if route.method != "*" and route.method.upper() != method.upper():
            continue
        # 检查路径匹配
        if match_path(route.path_pattern, path):
            return route

    return None


# ==================== 网关验证端点 ====================

@router.get("/verify")
async def verify_request(request: Request, db: Session = Depends(get_db)):
    """
    Nginx auth_request 调用的验证端点。
    默认策略：所有路径需要鉴权，除非匹配到 require_auth=False 的规则。
    返回 200 放行，401/403 拒绝。
    """
    original_uri = request.headers.get("X-Original-URI", "/")
    original_method = request.headers.get("X-Original-Method", "GET")
    api_key = request.headers.get("X-API-Key", "")

    # 查找匹配的路由规则
    route = find_matching_route(db, original_uri, original_method)

    # 如果匹配到规则且不需要鉴权，直接放行
    if route and not route.require_auth:
        return Response(status_code=200)

    # 默认策略：需要鉴权，验证 API Key
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="缺少API Key"
        )

    user = db.query(User).filter(User.api_key == api_key).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的API Key"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用"
        )

    # 检查IP白名单
    if user.enable_ip_whitelist and user.ip_whitelist:
        client_ip = request.headers.get("X-Real-IP", request.client.host)
        if not user.check_ip(client_ip):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"IP地址 {client_ip} 不在白名单中"
            )

    return Response(status_code=200)


# ==================== 路由管理 API ====================

@router.get("/routes", response_model=List[RouteResponse])
async def list_routes(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """获取所有路由规则"""
    routes = db.query(ProtectedRoute).order_by(ProtectedRoute.id).all()
    return routes


@router.post("/routes", response_model=RouteResponse, status_code=status.HTTP_201_CREATED)
async def create_route(
    route_data: RouteCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """新增路由规则"""
    # 检查是否已存在相同路径和方法的规则
    existing = db.query(ProtectedRoute).filter(
        ProtectedRoute.path_pattern == route_data.path_pattern,
        ProtectedRoute.method == route_data.method
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"路由规则已存在: {route_data.method} {route_data.path_pattern}"
        )

    route = ProtectedRoute(
        path_pattern=route_data.path_pattern,
        method=route_data.method,
        require_auth=route_data.require_auth,
        description=route_data.description,
        is_active=route_data.is_active
    )
    db.add(route)
    db.commit()
    db.refresh(route)
    return route


@router.put("/routes/{route_id}", response_model=RouteResponse)
async def update_route(
    route_id: int,
    route_update: RouteUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """更新路由规则"""
    route = db.query(ProtectedRoute).filter(ProtectedRoute.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="路由规则不存在"
        )

    if route_update.path_pattern is not None:
        route.path_pattern = route_update.path_pattern
    if route_update.method is not None:
        route.method = route_update.method
    if route_update.require_auth is not None:
        route.require_auth = route_update.require_auth
    if route_update.description is not None:
        route.description = route_update.description
    if route_update.is_active is not None:
        route.is_active = route_update.is_active

    db.commit()
    db.refresh(route)
    return route


@router.delete("/routes/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_route(
    route_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """删除路由规则"""
    route = db.query(ProtectedRoute).filter(ProtectedRoute.id == route_id).first()
    if not route:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="路由规则不存在"
        )

    db.delete(route)
    db.commit()


@router.post("/discover", response_model=RouteDiscoverResponse)
async def discover_routes(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    """从后端服务自动发现路由（通过 OpenAPI 文档）"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{BACKEND_URL}/openapi.json")
            resp.raise_for_status()
            openapi_spec = resp.json()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"无法连接后端服务: {str(e)}"
        )

    paths = openapi_spec.get("paths", {})
    imported_count = 0
    skipped_count = 0
    imported_routes = []

    for path, methods in paths.items():
        for method_str in methods.keys():
            method = method_str.upper()
            if method in ("GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"):
                # 检查是否已存在
                existing = db.query(ProtectedRoute).filter(
                    ProtectedRoute.path_pattern == path,
                    ProtectedRoute.method == method
                ).first()

                if existing:
                    skipped_count += 1
                    continue

                # 获取接口描述
                method_info = methods[method_str]
                description = method_info.get("summary", "") or method_info.get("description", "")

                route = ProtectedRoute(
                    path_pattern=path,
                    method=method,
                    require_auth=True,  # 默认需要鉴权
                    description=description[:255] if description else None,
                    is_active=True
                )
                db.add(route)
                imported_count += 1

    db.commit()

    # 返回所有路由
    all_routes = db.query(ProtectedRoute).order_by(ProtectedRoute.id).all()

    return RouteDiscoverResponse(
        imported=imported_count,
        skipped=skipped_count,
        routes=all_routes
    )
