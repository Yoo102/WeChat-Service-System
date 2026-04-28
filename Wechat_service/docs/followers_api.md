# 微信关注用户管理 API

## 功能说明

实现了微信公众号关注用户的获取、存储和查询功能。

## 数据库表结构

### wechat_followers 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键ID |
| openid | VARCHAR(64) | 用户OpenID（唯一索引） |
| subscribe | SMALLINT | 是否关注: 0=未关注, 1=已关注 |
| nickname | VARCHAR(128) | 用户昵称 |
| sex | SMALLINT | 性别: 0=未知, 1=男, 2=女 |
| language | VARCHAR(32) | 语言 |
| city | VARCHAR(64) | 城市 |
| province | VARCHAR(64) | 省份 |
| country | VARCHAR(64) | 国家 |
| headimgurl | VARCHAR(512) | 头像URL |
| subscribe_time | BIGINT | 关注时间戳 |
| unionid | VARCHAR(64) | UnionID |
| remark | VARCHAR(128) | 备注 |
| groupid | INT | 分组ID |
| tagid_list | TEXT | 标签ID列表(JSON) |
| subscribe_scene | VARCHAR(64) | 关注场景 |
| qr_scene | VARCHAR(128) | 二维码场景值 |
| qr_scene_str | VARCHAR(128) | 二维码场景描述 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

## API 接口

### 1. 同步关注用户列表

**接口**: `POST /api/v1/wechat/followers/sync`

**说明**: 从微信服务器获取所有关注用户并保存到数据库

**请求示例**:
```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/followers/sync
```

**响应示例**:
```json
{
  "status": "success",
  "message": "Followers synced successfully",
  "data": {
    "total": 150,
    "new": 10,
    "updated": 140
  }
}
```

### 2. 查询关注用户列表

**接口**: `GET /api/v1/wechat/followers`

**参数**:
- `page`: 页码，默认1
- `page_size`: 每页数量，默认20
- `subscribe`: 过滤条件，0=未关注，1=已关注，不传则查询全部

**请求示例**:
```bash
# 查询第1页，每页20条
curl http://127.0.0.1:8000/api/v1/wechat/followers?page=1&page_size=20

# 只查询已关注用户
curl http://127.0.0.1:8000/api/v1/wechat/followers?subscribe=1
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "followers": [
      {
        "id": 1,
        "openid": "oxxxxxxxxxxxxxx",
        "subscribe": 1,
        "nickname": "张三",
        "sex": 1,
        "language": "zh_CN",
        "city": "广州",
        "province": "广东",
        "country": "中国",
        "headimgurl": "http://...",
        "subscribe_time": 1234567890,
        "unionid": "oxxxxxxxxxxxxxx",
        "remark": "",
        "groupid": 0,
        "subscribe_scene": "ADD_SCENE_QR_CODE",
        "qr_scene": 0,
        "qr_scene_str": "",
        "created_at": "2025-04-15T10:00:00",
        "updated_at": "2025-04-15T10:00:00"
      }
    ],
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total": 150,
      "total_pages": 8
    }
  }
}
```

### 3. 根据OpenID查询用户

**接口**: `GET /api/v1/wechat/followers/{openid}`

**请求示例**:
```bash
curl http://127.0.0.1:8000/api/v1/wechat/followers/oxxxxxxxxxxxxxx
```

**响应示例**:
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "openid": "oxxxxxxxxxxxxxx",
    "subscribe": 1,
    "nickname": "张三",
    "sex": 1,
    "language": "zh_CN",
    "city": "广州",
    "province": "广东",
    "country": "中国",
    "headimgurl": "http://...",
    "subscribe_time": 1234567890,
    "unionid": "oxxxxxxxxxxxxxx",
    "remark": "",
    "groupid": 0,
    "tagid_list": "[1,2,3]",
    "subscribe_scene": "ADD_SCENE_QR_CODE",
    "qr_scene": 0,
    "qr_scene_str": "",
    "created_at": "2025-04-15T10:00:00",
    "updated_at": "2025-04-15T10:00:00"
  }
}
```

## 使用流程

### 1. 初始化数据库表

```bash
# 在项目根目录执行
python scripts/init_db.py
```

### 2. 首次同步用户数据

```bash
# 在服务器上执行
curl -X POST http://127.0.0.1:8000/api/v1/wechat/followers/sync
```

### 3. 查询用户列表

```bash
curl http://127.0.0.1:8000/api/v1/wechat/followers
```

## 注意事项

1. **首次同步时间**: 如果关注用户较多（如几千人），首次同步可能需要几分钟
2. **API 限制**: 微信 API 有调用频率限制，建议不要频繁同步
3. **定时同步**: 建议设置定时任务（如每天凌晨）自动同步用户数据
4. **数据更新**: 同步时会自动更新已存在用户的信息
5. **取消关注**: 用户取消关注后，`subscribe` 字段会更新为 0

## 错误处理

- `500`: 微信配置错误或内部服务器错误
- `502`: 微信 API 调用失败
- `404`: 用户不存在（查询单个用户时）
