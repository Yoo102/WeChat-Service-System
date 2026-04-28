# 微信群发消息 API 使用文档

## 接口说明

根据 OpenID 列表群发消息给指定用户。

## 接口地址

```
POST /api/v1/wechat/message/send
```

## 支持的消息类型

- `text` - 文本消息
- `image` - 图片消息
- `voice` - 语音消息
- `video` - 视频消息
- `mpnews` - 图文消息

## 请求示例

### 1. 发送文本消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "touser": ["openid1", "openid2", "openid3"],
    "msgtype": "text",
    "text": {
      "content": "你好，这是一条测试消息！"
    },
    "send_ignore_reprint": 0
  }'
```

### 2. 发送图片消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "touser": ["openid1", "openid2"],
    "msgtype": "image",
    "image": {
      "media_id": "MEDIA_ID"
    }
  }'
```

### 3. 发送图文消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "touser": ["openid1", "openid2"],
    "msgtype": "mpnews",
    "mpnews": {
      "articles": [
        {
          "thumb_media_id": "THUMB_MEDIA_ID",
          "author": "作者",
          "title": "标题",
          "content_source_url": "https://example.com",
          "content": "<p>这是图文消息的内容</p>",
          "digest": "摘要",
          "show_cover_pic": 1,
          "need_open_comment": 0,
          "only_fans_can_comment": 0
        }
      ]
    }
  }'
```

## 查询群发记录

```bash
# 获取最近的群发记录
curl http://127.0.0.1:8000/api/v1/wechat/message/logs

# 分页查询
curl "http://127.0.0.1:8000/api/v1/wechat/message/logs?limit=20&offset=0"
```

## 注意事项

1. **接收者数量限制**: 每次最多 10000 个 OpenID
2. **群发次数限制**: 每天有群发次数限制（根据公众号类型不同）
3. **原创校验**:
   - `send_ignore_reprint=0`: 检查原创（默认）
   - `send_ignore_reprint=1`: 忽略原创校验
4. **媒体文件**: 图片/语音/视频需要先上传到微信服务器获取 media_id
5. **图文消息**: 需要先创建图文素材

## 响应示例

### 成功响应

```json
{
  "errcode": 0,
  "errmsg": "ok",
  "msg_id": 1000001,
  "msg_data_id": 2000001
}
```

### 失败响应

```json
{
  "errcode": 40001,
  "errmsg": "invalid credential, access_token is invalid or not latest"
}
```

## 常见错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 40001 | access_token 无效 |
| 40003 | openid 不正确 |
| 45009 | 接口调用超过限制 |
| 48001 | api 功能未授权 |

## 完整示例：给所有关注用户发送消息

```bash
# 1. 先获取所有关注用户的 OpenID
curl http://127.0.0.1:8000/api/v1/wechat/followers > followers.json

# 2. 提取 OpenID 列表（使用 jq 工具）
openids=$(cat followers.json | jq -r '.data[].openid' | jq -R -s -c 'split("\n")[:-1]')

# 3. 发送消息
curl -X POST http://127.0.0.1:8000/api/v1/wechat/message/send \
  -H "Content-Type: application/json" \
  -d "{
    \"touser\": $openids,
    \"msgtype\": \"text\",
    \"text\": {
      \"content\": \"大家好，这是一条群发消息！\"
    }
  }"
```

## PowerShell 示例

```powershell
# 发送文本消息
$body = @{
    touser = @("openid1", "openid2")
    msgtype = "text"
    text = @{
        content = "你好，这是测试消息！"
    }
    send_ignore_reprint = 0
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/wechat/message/send" `
    -Method Post `
    -Body $body `
    -ContentType "application/json; charset=utf-8"
```
