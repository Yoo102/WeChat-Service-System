# Wechat Service

微信公众号后端服务模块，基于 FastAPI 框架，提供完整的微信公众号管理功能。

## 功能特性

- 微信消息回调处理
- 自定义菜单管理
- 粉丝管理和同步
- 标签管理和分组
- 群发消息（文本、图片、图文）
- 自动回复规则
- Token 管理和签名验证
- 健康检查和系统调试接口

## 快速开始

详细的开发和部署说明请参考主项目文档：

- [开发指南](../docs/DEVELOPMENT.md) - 本地开发环境搭建
- [部署指南](../docs/DEPLOYMENT.md) - 生产环境部署
- [系统架构](../docs/ARCHITECTURE.md) - 系统设计和架构

## 项目结构

```
Wechat_service/
├── app/                    # 应用代码
│   ├── api/               # API 路由
│   ├── core/              # 核心配置
│   ├── models/            # 数据库模型
│   ├── schemas/           # 数据验证
│   ├── services/          # 业务逻辑
│   └── main.py            # 应用入口
├── configs/               # 配置文件
├── scripts/               # 部署脚本
├── docs/                  # 项目文档
├── tests/                 # 测试用例
├── requirements/          # 依赖管理
└── pyproject.toml         # 项目配置
```

## API 文档

访问 `http://localhost:8000/docs` 查看完整的 API 文档。

主要接口包括：

- 健康检查：`GET /api/v1/health`
- 菜单管理：`POST/GET/DELETE /api/v1/wechat/menu`
- 粉丝管理：`POST/GET /api/v1/wechat/followers`
- 标签管理：`POST/PUT/DELETE/GET /api/v1/wechat/tags`
- 群发消息：`POST /api/v1/wechat/mass-messages`
- 自动回复：`GET /api/v1/wechat/autoreply`

详细 API 说明见 `docs/api.md`。

## 技术栈

- FastAPI 0.116+
- SQLAlchemy 2.0+
- MySQL
- Redis
- Python 3.11+

## 许可证

MIT License - 详见主项目 LICENSE 文件

## 自定义菜单管理

### 创建自定义菜单

在服务器上执行（推荐）：

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/menu \
  -H "Content-Type: application/json" \
  -d '{
  "button": [
    {
      "name": "微服务",
      "sub_button": [
        {
          "type": "view",
          "name": "课表查询",
          "url": "https://wfw.scuec.edu.cn/v2/2026/04/09"
        },
        {
          "type": "view",
          "name": "羽毛球场地预约",
          "url": "https://wfw.scuec.edu.cn/2021/08/29/book"
        }
      ]
    }
  ]
}'
```

### 查询当前菜单

```bash
curl http://127.0.0.1:8000/api/v1/wechat/menu
```

### 删除菜单

```bash
curl -X DELETE http://127.0.0.1:8000/api/v1/wechat/menu
```

### 菜单配置说明

- 一级菜单最多 3 个
- 每个一级菜单下最多 5 个二级菜单
- 菜单名称最长 16 个字符（中文占 2 个字符）
- 支持的按钮类型：
  - `view` - 跳转 URL
  - `click` - 点击推事件
  - `miniprogram` - 小程序
  - 更多类型见 `app/schemas/wechat.py`

## 自动回复管理

### 关注自动回复

当用户关注公众号时，系统会自动发送欢迎消息。

**配置方式**

编辑 `configs/autoreply_rules.json` 文件：

```json
{
  "subscribe": {
    "enabled": true,
    "message": "感谢关注！我们会为您提供最新的资讯和服务。"
  },
  "default": {
    "enabled": true,
    "message": "您好，我们已收到您的消息，会尽快回复。"
  },
  "keywords": [
    {
      "enabled": true,
      "keywords": ["帮助", "help"],
      "message": "您可以发送以下关键词获取帮助：\n1. 帮助 - 查看帮助信息\n2. 联系我们 - 获取联系方式"
    },
    {
      "enabled": true,
      "keywords": ["联系我们", "联系方式"],
      "message": "联系方式：\n客服电话：400-xxx-xxxx\n邮箱：service@example.com"
    }
  ]
}
```

**配置说明**

- `subscribe`: 关注自动回复
  - `enabled`: 是否启用（true/false）
  - `message`: 欢迎消息内容

- `default`: 默认消息回复（当没有匹配到关键词时）
  - `enabled`: 是否启用
  - `message`: 默认回复内容

- `keywords`: 关键词自动回复列表
  - `enabled`: 是否启用该规则
  - `keywords`: 关键词列表（支持多个）
  - `message`: 匹配到关键词后的回复内容

**工作原理**

1. 用户关注公众号 → 返回 `subscribe.message`
2. 用户发送文本消息 → 匹配 `keywords` 规则
3. 没有匹配到关键词 → 返回 `default.message`

**修改配置后生效**

修改 `autoreply_rules.json` 后需要重启服务：

```bash
# 服务器上重启服务
sudo systemctl restart wechat_service.service
```

### 获取自动回复规则

查询公众号当前使用的自动回复规则，包括关注后自动回复、消息自动回复、关键词自动回复。

```bash
# 在服务器上执行
curl http://127.0.0.1:8000/api/v1/wechat/autoreply
```

### 返回数据说明

```json
{
  "is_add_friend_reply_open": 1,
  "is_autoreply_open": 1,
  "add_friend_autoreply_info": {
    "type": "text",
    "content": "感谢关注"
  },
  "message_default_autoreply_info": {
    "type": "text",
    "content": "您好，我们会尽快回复"
  },
  "keyword_autoreply_info": {
    "list": [
      {
        "rule_name": "关键词规则1",
        "create_time": 1234567890,
        "reply_mode": "reply_all",
        "keyword_list_info": [...],
        "reply_list_info": [...]
      }
    ]
  }
}
```

### 字段说明

- `is_add_friend_reply_open`: 是否开启添加好友自动回复（0=关闭，1=开启）
- `is_autoreply_open`: 是否开启关键词自动回复（0=关闭，1=开启）
- `add_friend_autoreply_info`: 添加好友时的自动回复内容
- `message_default_autoreply_info`: 消息自动回复内容
- `keyword_autoreply_info`: 关键词自动回复规则列表

### 注意事项

- 此接口仅在服务器验证期间调用有效，不可在前端调用
- 自动回复规则需要在微信公众平台后台配置
- 接口返回的是当前生效的自动回复配置
- 图片/语音/视频消息的素材有效期为 3 天

## 标签管理

### 创建标签

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/tags \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{"name": "VIP用户"}'
```

### 获取标签列表

```bash
curl http://127.0.0.1:8000/api/v1/wechat/tags \
  -H "X-API-Key: your_api_key"
```

### 为用户打标签

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/tags/100/users \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "openid_list": ["openid1", "openid2", "openid3"]
  }'
```

### 编辑标签

```bash
curl -X PUT http://127.0.0.1:8000/api/v1/wechat/tags/100 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{"name": "高级VIP用户"}'
```

### 删除标签

```bash
curl -X DELETE http://127.0.0.1:8000/api/v1/wechat/tags/100 \
  -H "X-API-Key: your_api_key"
```

## 群发消息

### 向标签用户发送文本消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/mass-messages/text/tag/100 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "content": "亲爱的用户，感谢您的关注！"
  }'
```

### 向标签用户发送图片消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/mass-messages/image/tag/100 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "media_id": "media_id_from_wechat"
  }'
```

### 向标签用户发送图文消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/mass-messages/news/tag/100 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "media_ids": ["media_id_1", "media_id_2"]
  }'
```

### 向指定用户发送文本消息

```bash
curl -X POST http://127.0.0.1:8000/api/v1/wechat/mass-messages/text/openids \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key" \
  -d '{
    "openid_list": ["openid1", "openid2"],
    "content": "您好，这是一条个性化消息"
  }'
```

### 查询群发消息状态

```bash
curl http://127.0.0.1:8000/api/v1/wechat/mass-messages/3147483647/status \
  -H "X-API-Key: your_api_key"
```

### 标签管理和群发消息说明

- 一个用户最多可以打 100 个标签
- 同一个标签下最多可以有 100 万个用户
- 单次打标签最多 50 个用户
- 单次发送消息最多 10000 个用户
- 每个公众号每天最多可以发送 1 次群发消息
- 详细文档见 `docs/wechat_tags_and_mass_messages_api.md`

## Nginx 配置

服务器 Nginx 配置文件位置：`/etc/nginx/sites-available/default`


### 重启 Nginx

```bash
# 检查配置语法
sudo nginx -t

# 重新加载配置
sudo systemctl reload nginx

# 或完全重启
sudo systemctl restart nginx
```

### 常见问题

**问题 1**: 本地 curl 公网 IP 失败，但服务器本地成功

**原因**: Nginx 请求体大小限制或字符编码问题

**解决**: 增加 `client_max_body_size` 和设置 `charset utf-8`

**问题 2**: 502 Bad Gateway

**原因**: Gunicorn 未启动或端口不匹配

**解决**: 检查 `systemctl status wechat_service.service`

## 项目结构

```text
Wechat_service/
├── app/
│   ├── api/
│   │   ├── router.py              # API 路由汇总
│   │   └── v1/
│   │       ├── health.py          # 健康检查
│   │       ├── system.py          # 系统调试接口
│   │       ├── wechat_callback.py # 微信回调
│   │       ├── wechat_menu.py     # 自定义菜单
│   │       ├── wechat_followers.py # 粉丝管理
│   │       ├── wechat_message.py  # 群发消息
│   │       ├── wechat_autoreply.py # 自动回复
│   │       ├── wechat_tags.py     # 标签管理
│   │       └── wechat_mass_messages.py # 群发消息
│   ├── core/
│   │   ├── cache.py               # Redis 连接
│   │   ├── config.py              # 配置管理
│   │   ├── database.py            # 数据库连接
│   │   └── logger.py              # 日志配置
│   ├── models/
│   │   ├── follower.py            # 粉丝模型
│   │   ├── message_log.py         # 消息记录模型
│   │   └── tag.py                 # 标签模型
│   ├── schemas/
│   │   ├── menu.py                # 菜单数据模型
│   │   ├── message.py             # 消息数据模型
│   │   ├── autoreply.py           # 自动回复数据模型
│   │   └── wechat.py              # 微信相关模型
│   ├── services/
│   │   └── wechat/
│   │       ├── token_service.py   # access_token 管理
│   │       ├── menu_service.py    # 菜单管理
│   │       ├── message_service.py # 消息处理
│   │       ├── message_send_service.py # 群发消息
│   │       ├── follower_service.py # 粉丝管理
│   │       ├── tag_service.py     # 标签管理
│   │       ├── mass_message_service.py # 群发消息服务
│   │       ├── autoreply_service.py # 自动回复
│   │       └── sign_service.py    # 签名验证
│   └── main.py                    # FastAPI 应用入口
├── configs/
│   ├── .env.dev.example           # 本地开发环境变量模板
│   └── .env.prod.example          # 生产环境变量模板
├── scripts/
│   ├── upload_release.ps1         # 本地上传脚本 (Windows)
│   ├── upload_release.sh          # 本地上传脚本 (Linux/macOS)
│   ├── deploy_release.sh          # 服务器部署脚本
│   ├── bootstrap_server.sh        # 服务器初始化脚本
│   ├── create_menu.ps1            # 创建菜单脚本 (PowerShell)
│   ├── create_menu.sh             # 创建菜单脚本 (Bash)
│   └── wechat_service.service     # systemd 服务文件
├── docs/
│   └── menu_structure.json        # 菜单结构示例
├── tests/
│   └── test_health.py             # 测试用例
├── .gitignore                     # Git 忽略文件
├── pyproject.toml                 # 项目依赖配置
└── README.md                      # 项目文档
```

## 环境变量配置

### 开发环境 (.env.dev.example)

```env
# 应用配置
APP_NAME=Wechat Service
APP_VERSION=0.1.0
ENVIRONMENT=dev

# 微信公众号配置
WECHAT_APP_ID=your_app_id
WECHAT_APP_SECRET=your_app_secret
WECHAT_TOKEN=your_token

# 数据库配置
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/wechat_db

# Redis 配置
REDIS_URL=redis://localhost:6379/0

# 调试开关
ENABLE_DEBUG_API=true
```

### 生产环境 (.env.prod.example)

```env
# 应用配置
APP_NAME=Wechat Service
APP_VERSION=0.1.0
ENVIRONMENT=prod

# 微信公众号配置
WECHAT_APP_ID=your_production_app_id
WECHAT_APP_SECRET=your_production_app_secret
WECHAT_TOKEN=your_production_token

# 数据库配置
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/wechat_prod

# Redis 配置
REDIS_URL=redis://localhost:6379/0

# 调试开关（生产环境建议关闭）
ENABLE_DEBUG_API=false
```

## 团队协作规范

### Git 工作流

1. **功能开发**: 从 `main` 分支创建功能分支
   ```bash
   git checkout -b feature/menu-management
   ```

2. **提交代码**: 使用清晰的提交信息
   ```bash
   git commit -m "feat: add custom menu API"
   ```

3. **合并代码**: 通过 Pull Request 合并到 `main`

### 代码规范

- 使用 `black` 格式化代码
- 使用 `ruff` 进行代码检查
- 编写单元测试覆盖核心功能
- API 接口必须添加文档字符串

### 部署流程

1. 本地测试通过
2. 提交代码并合并到 `main`
3. 打标签发布版本
4. 上传到服务器
5. 服务器执行部署脚本
6. 验证服务状态
