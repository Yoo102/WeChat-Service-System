# 微信公众号自定义菜单 API 文档

## 1. 接口概述

自定义菜单是微信公众号的重要功能，允许开发者为公众号创建最多 3 级菜单。

---

## 2. 创建菜单接口

### 2.1 接口调用说明

**请求方式**: POST

**请求 URL**:
```
https://api.weixin.qq.com/cgi-bin/menu/create?access_token=ACCESS_TOKEN
```

**参数说明**:
- `access_token`: 微信公众号的 access_token（有效期 2 小时）

---

## 3. 请求参数格式

### 3.1 菜单结构

```json
{
  "button": [
    {
      "type": "click",
      "name": "菜单名称",
      "key": "EVENTKEY"
    },
    {
      "type": "view",
      "name": "菜单名称",
      "url": "http://www.qq.com"
    },
    {
      "name": "菜单名称",
      "sub_button": [
        {
          "type": "view",
          "name": "子菜单名称",
          "url": "http://www.qq.com"
        },
        {
          "type": "click",
          "name": "子菜单名称",
          "key": "EVENTKEY"
        }
      ]
    }
  ]
}
```

### 3.2 按钮类型说明

| 类型 | 说明 | 必需参数 |
|------|------|----------|
| `click` | 点击推事件 | name, key |
| `view` | 跳转 URL | name, url |
| `scancode_waitmsg` | 扫一扫待提示 | name, key |
| `scancode_push_msg` | 扫一扫推事件 | name, key |
| `pic_photo_or_album` | 拍照或者拍照识图 | name, key |
| `pic_weixin` | 微信相册发图 | name, key |
| `location_select` | 发送位置 | name, key |
| `media_id` | 发送图文消息 | name, media_id |
| `view_limited` | 跳转图文消息 URL | name, media_id |
| `miniprogram` | 小程序 | name, appid, pagepath |

### 3.3 字段说明

| 字段 | 类型 | 说明 | 限制 |
|------|------|------|------|
| button | array | 一级菜单数组 | 最多 3 个 |
| name | string | 菜单名称 | 1-16 个字符 |
| type | string | 菜单类型 | 见上表 |
| key | string | 菜单 KEY 值 | 1-64 个字符 |
| url | string | 网页链接 | 需 http/https 开头 |
| sub_button | array | 二级菜单数组 | 最多 5 个 |
| media_id | string | 图文消息 ID | - |
| appid | string | 小程序 appid | - |
| pagepath | string | 小程序页面路径 | - |

---

## 4. 响应格式

### 4.1 成功响应

```json
{
  "errcode": 0,
  "errmsg": "ok"
}
```

### 4.2 错误响应

```json
{
  "errcode": 40001,
  "errmsg": "invalid credential, access_token expired"
}
```

### 4.3 常见错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 40001 | access_token 无效或过期 |
| 40002 | 不合法的 access_token |
| 40003 | 不合法的 openid |
| 40004 | 不合法的媒体文件类型 |
| 40005 | 不合法的文件类型 |
| 40006 | 不合法的文件大小 |
| 40007 | 不合法的 media_id |
| 40008 | 不合法的 message_type |
| 40009 | 不合法的 image_size |
| 40010 | 不合法的 voice_size |
| 40011 | 不合法的 video_size |
| 40012 | 不合法的 thumb_size |
| 40013 | 不合法的 appid |
| 40014 | 不合法的 access_token |
| 40015 | 不合法的菜单类型 |
| 40016 | 不合法的按钮个数 |
| 40017 | 不合法的按钮类型 |
| 40018 | 不合法的按钮大小 |
| 40019 | 不合法的按钮 URL |
| 40020 | 不合法的菜单 ID |
| 40021 | 不合法的菜单名称 |
| 40022 | 不合法的菜单 KEY |
| 40023 | 不合法的菜单 media_id |
| 40024 | 不合法的菜单 appid |
| 40025 | 不合法的菜单 pagepath |

---

## 5. 完整示例

### 5.1 创建包含子菜单的菜单

```json
{
  "button": [
    {
      "type": "click",
      "name": "今日歌曲",
      "key": "V1001_TODAY_MUSIC"
    },
    {
      "name": "菜单",
      "sub_button": [
        {
          "type": "view",
          "name": "搜索",
          "url": "http://www.soso.com"
        },
        {
          "type": "view",
          "name": "视频",
          "url": "http://v.qq.com"
        },
        {
          "type": "click",
          "name": "赞一下我们",
          "key": "V1001_GOOD"
        }
      ]
    },
    {
      "name": "扫码",
      "sub_button": [
        {
          "type": "scancode_waitmsg",
          "name": "扫一扫",
          "key": "V1001_SCAN"
        },
        {
          "type": "scancode_push_msg",
          "name": "扫一扫推事件",
          "key": "V1001_SCAN_PUSH"
        }
      ]
    }
  ]
}
```

### 5.2 Python 实现示例

```python
import httpx
import json

class WeChatMenuService:
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.api_url = "https://api.weixin.qq.com/cgi-bin/menu/create"

    def create_menu(self, menu_data: dict) -> dict:
        """创建自定义菜单"""
        params = {"access_token": self.access_token}

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.api_url,
                params=params,
                json=menu_data,
                timeout=10.0
            )
            return response.json()

    def get_menu(self) -> dict:
        """获取菜单"""
        url = "https://api.weixin.qq.com/cgi-bin/menu/get"
        params = {"access_token": self.access_token}

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            return response.json()

    def delete_menu(self) -> dict:
        """删除菜单"""
        url = "https://api.weixin.qq.com/cgi-bin/menu/delete"
        params = {"access_token": self.access_token}

        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
            return response.json()

# 使用示例
menu_data = {
    "button": [
        {
            "type": "click",
            "name": "今日歌曲",
            "key": "V1001_TODAY_MUSIC"
        },
        {
            "type": "view",
            "name": "搜索",
            "url": "http://www.qq.com"
        },
        {
            "name": "菜单",
            "sub_button": [
                {
                    "type": "view",
                    "name": "搜索",
                    "url": "http://www.soso.com"
                },
                {
                    "type": "click",
                    "name": "赞一下我们",
                    "key": "V1001_GOOD"
                }
            ]
        }
    ]
}

# service = WeChatMenuService(access_token="your_token")
# result = await service.create_menu(menu_data)
```

---

## 6. 重要限制和注意事项

### 6.1 菜单限制

- **一级菜单**: 最多 3 个
- **二级菜单**: 每个一级菜单最多 5 个子菜单
- **菜单名称**: 1-16 个字符（中文算 2 个字符）
- **菜单 KEY**: 1-64 个字符
- **URL 长度**: 不超过 1024 字节

### 6.2 生效时间

- 菜单创建后，需要 24 小时才能生效
- 修改菜单后，需要 24 小时才能生效
- 删除菜单后，立即生效

### 6.3 特殊说明

- `access_token` 有效期为 2 小时，需要定期刷新
- 同一个公众号，最多只能创建 1 个菜单
- 创建新菜单会覆盖旧菜单
- 菜单中的 URL 必须是 http 或 https 开头
- 菜单中的中文字符需要 UTF-8 编码

### 6.4 菜单事件

当用户点击菜单时，微信服务器会向你的服务器发送 POST 请求：

```xml
<xml>
  <ToUserName><![CDATA[toUser]]></ToUserName>
  <FromUserName><![CDATA[FromUser]]></FromUserName>
  <CreateTime>123456789</CreateTime>
  <MsgType><![CDATA[event]]></MsgType>
  <Event><![CDATA[CLICK]]></Event>
  <EventKey><![CDATA[EVENTKEY]]></EventKey>
</xml>
```

---

## 7. 与项目的集成建议

### 7.1 在 FastAPI 中的实现

```python
# app/services/wechat/menu_service.py
from typing import Dict, Any
import httpx
from app.core.logger import logger

class MenuService:
    def __init__(self, token_service):
        self.token_service = token_service
        self.api_base = "https://api.weixin.qq.com/cgi-bin/menu"

    async def create_menu(self, menu_config: Dict[str, Any]) -> Dict[str, Any]:
        """创建菜单"""
        try:
            token = await self.token_service.get_access_token()

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_base}/create",
                    params={"access_token": token},
                    json=menu_config,
                    timeout=10.0
                )

                result = response.json()

                if result.get("errcode") == 0:
                    logger.info("菜单创建成功")
                else:
                    logger.error(f"菜单创建失败: {result.get('errmsg')}")

                return result
        except Exception as e:
            logger.error(f"创建菜单异常: {str(e)}")
            raise
```

### 7.2 API 端点

```python
# app/api/v1/wechat.py
from fastapi import APIRouter, HTTPException
from app.services.wechat.menu_service import MenuService

router = APIRouter()

@router.post("/api/v1/wechat/menu/create")
async def create_menu(menu_config: dict, menu_service: MenuService):
    """创建自定义菜单"""
    result = await menu_service.create_menu(menu_config)

    if result.get("errcode") != 0:
        raise HTTPException(
            status_code=400,
            detail=result.get("errmsg", "菜单创建失败")
        )

    return {"status": "success", "message": "菜单创建成功"}
```

---

## 8. 参考资源

- 微信公众号开发文档: https://developers.weixin.qq.com/doc/service/
- 自定义菜单 API: https://developers.weixin.qq.com/doc/service/api/custommenu/
- 菜单事件处理: https://developers.weixin.qq.com/doc/service/api/custommenu/menu_event.html
