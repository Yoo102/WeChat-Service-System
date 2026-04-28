# 微信自动回复 API 文档

## 概述

自动回复 API 允许你管理微信公众号的自动回复规则。包括：

- **关注回复**：用户关注公众号时的自动回复
- **消息回复**：用户发送消息时的自动回复
- **关键词回复**：根据关键词触发的自动回复

## API 端点

### 获取自动回复规则

**端点**: `GET /api/v1/wechat/autoreply`

**描述**: 获取公众号当前使用的自动回复配置。

**请求示例**:

```bash
curl -X GET http://your-server.com/api/v1/wechat/autoreply \
  -H "Content-Type: application/json"
```

**成功响应** (200):

```json
{
  "is_add_friend_reply_open": 1,
  "is_autoreply_open": 1,
  "add_friend_autoreply_info": {
    "type": "text",
    "content": "感谢关注我们！"
  },
  "message_default_autoreply_info": {
    "type": "text",
    "content": "我们已收到您的消息，稍后会回复。"
  },
  "keyword_autoreply_info": [
    {
      "keyword": "你好",
      "reply_list": [
        {
          "type": "text",
          "content": "你好！有什么可以帮助你的吗？"
        }
      ]
    },
    {
      "keyword": "帮助",
      "reply_list": [
        {
          "type": "text",
          "content": "请访问我们的帮助中心：https://example.com/help"
        }
      ]
    }
  ]
}
```

**错误响应** (502):

```json
{
  "detail": "WeChat API error: 40001 invalid credential, access_token expired"
}
```

## 配置

### 自动回复规则文件

自动回复规则可以在 `configs/autoreply_rules.json` 中配置：

```json
{
  "subscribe": {
    "type": "text",
    "content": "感谢关注！我们提供微信公众号管理服务。"
  },
  "default": {
    "type": "text",
    "content": "我们已收到您的消息，我们的团队会尽快回复。"
  },
  "keywords": [
    {
      "keyword": "你好",
      "reply": {
        "type": "text",
        "content": "你好！今天有什么可以帮助你的吗？"
      }
    },
    {
      "keyword": "帮助",
      "reply": {
        "type": "text",
        "content": "获取帮助，请访问：https://example.com/help"
      }
    },
    {
      "keyword": "联系",
      "reply": {
        "type": "text",
        "content": "联系我们：support@example.com"
      }
    }
  ]
}
```

## 消息类型

自动回复系统支持以下消息类型：

| 类型 | 描述 | 示例 |
|------|------|------|
| `text` | 纯文本消息 | "你好，有什么可以帮助你的吗？" |
| `image` | 图片消息 | 图片 URL 或媒体 ID |
| `voice` | 语音消息 | 语音 URL 或媒体 ID |
| `video` | 视频消息 | 视频 URL 或媒体 ID |
| `news` | 图文消息 | 图文 URL 或媒体 ID |

## 常见错误码

| 错误码 | 描述 | 解决方案 |
|--------|------|----------|
| 40001 | access_token 无效或过期 | 检查 .env 配置，刷新 token |
| 40013 | 不合法的 appid | 验证 .env 中的 WECHAT_APP_ID |
| 40014 | 不合法的 app secret | 验证 .env 中的 WECHAT_APP_SECRET |
| 41001 | 缺少 access_token 参数 | 确保 token 已正确配置 |
| 41002 | 不合法的 access_token | Token 可能已过期，需要刷新 |
| 42001 | access_token 已过期 | 刷新 token |
| 43002 | 需要 POST 方法 | 使用 POST 而不是 GET |
| 43003 | 需要 HTTPS | 使用 HTTPS 调用 API |
| 43004 | 需要 JSON 格式 | 以 JSON 格式发送数据 |
| 43005 | 需要 POST 原始数据 | 发送 POST 原始数据 |

## Python 示例

### 使用 requests 库

```python
import requests

# 获取自动回复配置
response = requests.get(
    "http://your-server.com/api/v1/wechat/autoreply"
)

if response.status_code == 200:
    autoreply_config = response.json()
    print("自动回复配置：")
    print(f"关注回复：{autoreply_config.get('add_friend_autoreply_info')}")
    print(f"默认回复：{autoreply_config.get('message_default_autoreply_info')}")
    print(f"关键词回复：{autoreply_config.get('keyword_autoreply_info')}")
else:
    print(f"错误：{response.status_code}")
    print(response.json())
```

### 使用 httpx 库（异步）

```python
import httpx
import asyncio

async def get_autoreply():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://your-server.com/api/v1/wechat/autoreply"
        )
        return response.json()

result = asyncio.run(get_autoreply())
print(result)
```

## 测试

### 本地测试

```bash
# 1. 启动本地服务
cd C:\path\to\Wechat_service
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# 2. 测试获取自动回复配置
curl -X GET http://localhost:8000/api/v1/wechat/autoreply \
  -H "Content-Type: application/json"
```

### 服务器测试

```bash
# SSH 登录服务器
ssh user@your-server.com

# 测试获取自动回复配置
curl -X GET http://127.0.0.1:8000/api/v1/wechat/autoreply \
  -H "Content-Type: application/json"

# 查看服务日志
journalctl -u wechat_service.service -f
```

## 最佳实践

1. **保持消息简洁**：微信对消息长度有限制
2. **使用友好的语言**：自动回复应该热情且有帮助
3. **提供替代方案**：包含联系信息或链接以获得进一步帮助
4. **充分测试**：用不同的消息类型测试自动回复
5. **监控响应**：跟踪哪些关键词触发最多回复
6. **定期更新**：保持自动回复内容新鲜和相关

## 故障排查

### 自动回复不工作

**症状**：消息没有被自动回复

**解决方案**:
1. 检查微信公众号设置中是否启用了自动回复
2. 验证自动回复配置是否正确
3. 检查服务日志：`journalctl -u wechat_service.service -f`
4. 确保 access_token 有效且未过期
5. 验证消息回调是否正确配置

### Access token 过期

**症状**：`40001 invalid credential, access_token expired`

**解决方案**:
1. 检查 .env 配置中的 WECHAT_APP_ID 和 WECHAT_APP_SECRET 是否正确
2. 重启服务以刷新 token
3. 检查 Redis 连接（如果启用了缓存）
4. 验证微信 API 凭证是否正确

### 配置未加载

**症状**：`autoreply_rules.json` 中的自动回复规则未被使用

**解决方案**:
1. 验证 JSON 文件语法是否正确
2. 检查文件权限：`ls -la configs/autoreply_rules.json`
3. 修改配置后重启服务
4. 检查服务日志中的解析错误

## API 文档

启动服务后，访问以下地址查看完整 API 文档：

- **Swagger UI**: http://your-server.com/docs
- **ReDoc**: http://your-server.com/redoc
