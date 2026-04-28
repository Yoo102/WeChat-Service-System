"""WeChat tag management and mass message API documentation."""

# 标签管理 API 文档

## 概述

标签管理功能用于为微信公众号的关注用户进行分类管理，支持创建、编辑、删除标签，以及为用户打标签等操作。

## 标签管理接口

### 1. 创建标签

**请求**

```
POST /api/v1/wechat/tags
Content-Type: application/json
X-API-Key: your_api_key

{
  "name": "VIP用户"
}
```

**响应**

```json
{
  "status": "success",
  "message": "Tag created successfully",
  "data": {
    "tag_id": 100,
    "name": "VIP用户"
  }
}
```

**参数说明**

- `name` (string, required): 标签名称，长度限制 30 个字符以内

**错误响应**

```json
{
  "detail": "Failed to create tag: WeChat API error"
}
```

---

### 2. 编辑标签

**请求**

```
PUT /api/v1/wechat/tags/{tag_id}
Content-Type: application/json
X-API-Key: your_api_key

{
  "name": "高级VIP用户"
}
```

**响应**

```json
{
  "status": "success",
  "message": "Tag updated successfully",
  "data": {
    "tag_id": 100,
    "name": "高级VIP用户"
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `name` (string, required): 新的标签名称

---

### 3. 删除标签

**请求**

```
DELETE /api/v1/wechat/tags/{tag_id}
X-API-Key: your_api_key
```

**响应**

```json
{
  "status": "success",
  "message": "Tag deleted successfully",
  "data": {
    "tag_id": 100
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID

---

### 4. 获取标签列表

**请求**

```
GET /api/v1/wechat/tags
X-API-Key: your_api_key
```

**响应**

```json
{
  "status": "success",
  "data": {
    "tags": [
      {
        "tag_id": 100,
        "name": "VIP用户",
        "count": 50
      },
      {
        "tag_id": 101,
        "name": "普通用户",
        "count": 200
      }
    ]
  }
}
```

**返回字段说明**

- `tag_id` (integer): 微信标签ID
- `name` (string): 标签名称
- `count` (integer): 标签下的用户数

---

### 5. 批量为用户打标签

**请求**

```
POST /api/v1/wechat/tags/{tag_id}/users
Content-Type: application/json
X-API-Key: your_api_key

{
  "openid_list": [
    "OPENID1",
    "OPENID2",
    "OPENID3"
  ]
}
```

**响应**

```json
{
  "status": "success",
  "message": "Users tagged successfully",
  "data": {
    "tag_id": 100,
    "count": 3
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `openid_list` (array, required): 用户OpenID列表，单次请求最多 50 个

**注意事项**

- 一个用户最多可以打 100 个标签
- 同一个标签下最多可以有 100 万个用户

---

### 6. 删除用户标签

**请求**

```
DELETE /api/v1/wechat/tags/{tag_id}/users/{openid}
X-API-Key: your_api_key
```

**响应**

```json
{
  "status": "success",
  "message": "User untagged successfully",
  "data": {
    "tag_id": 100,
    "count": 1
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `openid` (string, path): 用户OpenID

---

### 7. 获取标签下的用户列表

**请求**

```
GET /api/v1/wechat/tags/{tag_id}/users
X-API-Key: your_api_key
```

**响应**

```json
{
  "status": "success",
  "data": {
    "count": 3,
    "data": {
      "openid": [
        "OPENID1",
        "OPENID2",
        "OPENID3"
      ]
    },
    "next_openid": "OPENID4"
  }
}
```

**返回字段说明**

- `count` (integer): 本次返回的用户数
- `data.openid` (array): 用户OpenID列表
- `next_openid` (string): 下一页的起始OpenID，为空表示已到最后一页

**分页说明**

- 单次返回最多 10000 个用户
- 使用 `next_openid` 进行分页查询

---

## 群发消息接口

### 1. 向标签用户发送文本消息

**请求**

```
POST /api/v1/wechat/mass-messages/text/tag/{tag_id}
Content-Type: application/json
X-API-Key: your_api_key

{
  "content": "亲爱的用户，感谢您的关注！"
}
```

**响应**

```json
{
  "status": "success",
  "message": "Message sent successfully",
  "data": {
    "msg_id": 3147483647,
    "tag_id": 100
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `content` (string, required): 消息内容，长度限制 2048 个字符

---

### 2. 向标签用户发送图片消息

**请求**

```
POST /api/v1/wechat/mass-messages/image/tag/{tag_id}
Content-Type: application/json
X-API-Key: your_api_key

{
  "media_id": "media_id_from_wechat"
}
```

**响应**

```json
{
  "status": "success",
  "message": "Image sent successfully",
  "data": {
    "msg_id": 3147483647,
    "tag_id": 100
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `media_id` (string, required): 图片素材ID（需先上传到微信）

---

### 3. 向标签用户发送图文消息

**请求**

```
POST /api/v1/wechat/mass-messages/news/tag/{tag_id}
Content-Type: application/json
X-API-Key: your_api_key

{
  "media_ids": [
    "media_id_1",
    "media_id_2"
  ]
}
```

**响应**

```json
{
  "status": "success",
  "message": "News sent successfully",
  "data": {
    "msg_id": 3147483647,
    "tag_id": 100
  }
}
```

**参数说明**

- `tag_id` (integer, path): 微信标签ID
- `media_ids` (array, required): 图文素材ID列表

---

### 4. 向指定用户列表发送文本消息

**请求**

```
POST /api/v1/wechat/mass-messages/text/openids
Content-Type: application/json
X-API-Key: your_api_key

{
  "openid_list": [
    "OPENID1",
    "OPENID2"
  ],
  "content": "您好，这是一条个性化消息"
}
```

**响应**

```json
{
  "status": "success",
  "message": "Message sent successfully",
  "data": {
    "msg_id": 3147483647,
    "count": 2
  }
}
```

**参数说明**

- `openid_list` (array, required): 用户OpenID列表，单次最多 10000 个
- `content` (string, required): 消息内容

---

### 5. 获取群发消息的发送状态

**请求**

```
GET /api/v1/wechat/mass-messages/{msg_id}/status
X-API-Key: your_api_key
```

**响应**

```json
{
  "status": "success",
  "data": {
    "msg_id": 3147483647,
    "msg_status": "SEND_SUCCESS",
    "total_count": 100,
    "filter_count": 100,
    "send_count": 100,
    "error_count": 0
  }
}
```

**返回字段说明**

- `msg_id` (integer): 消息ID
- `msg_status` (string): 消息状态
  - `SEND_SUCCESS` - 发送成功
  - `SENDING` - 发送中
  - `SEND_FAIL` - 发送失败
  - `DELETE` - 已删除
  - `RECALL` - 已撤回
- `total_count` (integer): 粉丝总数
- `filter_count` (integer): 过滤后的粉丝数
- `send_count` (integer): 已发送的粉丝数
- `error_count` (integer): 发送失败的粉丝数

---

## 使用流程示例

### 场景：为VIP用户发送促销消息

**第一步：创建标签**

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/tags \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{"name": "VIP用户"}'
```

返回 `tag_id: 100`

**第二步：为用户打标签**

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/tags/100/users \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "openid_list": ["openid1", "openid2", "openid3"]
  }'
```

**第三步：向标签用户发送消息**

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/mass-messages/text/tag/100 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "content": "尊敬的VIP用户，我们为您准备了专属优惠！"
  }'
```

返回 `msg_id: 3147483647`

**第四步：查询发送状态**

```bash
curl http://127.0.0.1:8000/api/v1/wechat/mass-messages/3147483647/status \
  -H "X-API-Key: your_api_key"
```

---

## 错误处理

### 常见错误码

| 错误码 | 说明 | 解决方案 |
|--------|------|--------|
| 40001 | 不合法的access_token | 检查微信配置，确保APP_ID和APP_SECRET正确 |
| 40002 | 不合法的grant_type | 内部错误，联系开发者 |
| 40003 | 不合法的OpenID | 检查OpenID是否正确 |
| 40004 | 不合法的媒体文件类型 | 检查上传的媒体类型 |
| 40005 | 不合法的文件类型 | 检查文件格式 |
| 40006 | 不合法的文件大小 | 文件过大，请压缩 |
| 40007 | 不合法的user_ticket | 用户票据过期 |
| 40008 | 不合法的url | 检查URL格式 |
| 40009 | 不合法的secret | 检查密钥 |
| 40010 | 不合法的media_id | 检查media_id是否存在 |
| 40011 | 不合法的thumb_media_id | 检查缩略图media_id |
| 40012 | 不合法的appid | 检查APP_ID |
| 40013 | 不合法的access_token | 重新获取access_token |
| 40014 | 不合法的menu_type | 检查菜单类型 |
| 40015 | 不合法的button_size | 按钮数量超限 |
| 40016 | 不合法的button_type | 检查按钮类型 |
| 40017 | 不合法的button_size | 按钮大小超限 |
| 40018 | 不合法的url | URL格式错误 |
| 40019 | 不合法的custom_menu_user | 用户不存在 |
| 40020 | 不合法的oauth_code | OAuth授权码过期 |

### 微信API错误响应示例

```json
{
  "errcode": 40001,
  "errmsg": "invalid access_token"
}
```

---

## 限制说明

### 接口调用频率限制

- 群发消息：每个公众号每天最多可以发送 1 次群发消息
- 标签管理：无特殊限制

### 消息内容限制

- 文本消息：最多 2048 个字符
- 图片消息：单个图片最大 2MB
- 图文消息：最多 8 篇

### 用户数量限制

- 单次打标签：最多 50 个用户
- 单次发送消息：最多 10000 个用户
- 标签下用户数：最多 100 万个

---

## 安全建议

1. **API密钥管理**
   - 不要在代码中硬编码API密钥
   - 使用环境变量存储敏感信息
   - 定期轮换API密钥

2. **请求验证**
   - 所有请求都需要提供有效的 `X-API-Key` 头
   - 建议使用HTTPS加密传输

3. **数据保护**
   - 不要在日志中记录用户OpenID
   - 定期备份数据库
   - 遵守微信数据隐私政策

---

## 常见问题

**Q: 如何获取media_id？**

A: 需要先通过微信素材管理接口上传图片或图文，获取返回的media_id。

**Q: 群发消息失败怎么办？**

A: 检查以下几点：
- 标签ID是否正确
- 用户是否已关注公众号
- 消息内容是否合规
- 是否超过每天的群发限制

**Q: 如何批量为大量用户打标签？**

A: 由于单次最多50个用户，建议分批调用接口。可以编写脚本循环调用。

**Q: 标签是否支持嵌套？**

A: 不支持。微信标签是平级的，不支持嵌套结构。

---

