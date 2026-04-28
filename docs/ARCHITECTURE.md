# 系统架构

## 目录

- [整体架构](#整体架构)
- [子系统设计](#子系统设计)
- [数据流](#数据流)
- [技术选型](#技术选型)
- [部署架构](#部署架构)

## 整体架构

WeChat Service System 采用微服务架构，由两个独立的 FastAPI 应用组成：

```
┌─────────────────────────────────────────────────────────────┐
│                     客户端请求                               │
└────────────────────────┬────────────────────────────────────┘
                         │
                    ┌────▼────┐
                    │  Nginx   │ (反向代理)
                    └────┬────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
   ┌────▼────┐      ┌────▼────┐     ┌────▼────┐
   │ API网关 │      │管理界面 │     │应用服务 │
   └────┬────┘      └────┬────┘     └────┬────┘
        │                │                │
        │           ┌────▼────────────────┘
        │           │
        │      ┌────▼──────────────┐
        │      │  usr_system       │
        │      │  (鉴权系统)       │
        │      │  - API Key 验证   │
        │      │  - 用户管理       │
        │      │  - 权限控制       │
        │      │  - IP 白名单      │
        │      └────┬──────────────┘
        │           │
        │      ┌────▼──────────────┐
        └─────►│ Wechat_service    │
               │ (核心服务)        │
               │ - 菜单管理        │
               │ - 粉丝管理        │
               │ - 消息处理        │
               │ - 标签管理        │
               │ - 自动回复        │
               └────┬──────────────┘
                    │
            ┌───────┴────────┐
            │                │
        ┌───▼──┐        ┌───▼──┐
        │MySQL │        │Redis │
        └──────┘        └──────┘
```

## 子系统设计

### 1. usr_system (用户鉴权系统)

**职责**：
- API Key 认证和授权
- 用户和权限管理
- API 网关功能
- 请求拦截和转发

**核心模块**：

```
usr_system/
├── app.py              # FastAPI 应用入口
├── routes.py           # 用户管理 API
├── gateway.py          # API 网关逻辑
├── auth.py             # 认证和授权
├── models.py           # 数据库模型
│   ├── User            # 用户表
│   └── ProtectedRoute  # 受保护路由表
├── schemas.py          # 数据验证模型
├── database.py         # 数据库连接
├── config.py           # 配置管理
└── static/             # Web 管理界面
    ├── index.html      # 登录/注册
    └── dashboard.html  # 管理控制台
```

**数据库表**：

```sql
-- 用户表
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    api_key VARCHAR(64) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    ip_whitelist TEXT,
    enable_ip_whitelist BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME
);

-- 受保护路由表
CREATE TABLE protected_routes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    path VARCHAR(255) NOT NULL,
    method VARCHAR(10) NOT NULL,
    require_auth BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

**认证流程**：

```
请求 → 提取 API Key
      ↓
   验证 API Key
      ↓
   检查用户状态
      ↓
   检查 IP 白名单
      ↓
   检查权限
      ↓
   通过 ✓ / 拒绝 ✗
```

### 2. Wechat_service (微信服务核心)

**职责**：
- 微信公众号业务逻辑处理
- 消息回调处理
- 菜单、粉丝、标签、消息等管理
- Token 管理和签名验证

**核心模块**：

```
Wechat_service/
├── app/
│   ├── main.py                 # FastAPI 应用入口
│   ├── api/
│   │   ├── router.py           # 路由汇总
│   │   └── v1/
│   │       ├── health.py       # 健康检查
│   │       ├── system.py       # 系统接口
│   │       ├── wechat_callback.py    # 回调处理
│   │       ├── wechat_menu.py        # 菜单管理
│   │       ├── wechat_followers.py   # 粉丝管理
│   │       ├── wechat_tags.py        # 标签管理
│   │       ├── wechat_message.py     # 消息处理
│   │       ├── wechat_autoreply.py   # 自动回复
│   │       └── wechat_mass_messages.py # 群发消息
│   ├── core/
│   │   ├── config.py           # 配置管理
│   │   ├── database.py         # 数据库连接
│   │   ├── cache.py            # Redis 缓存
│   │   ├── logger.py           # 日志配置
│   │   └── security.py         # 安全相关
│   ├── models/
│   │   ├── follower.py         # 粉丝模型
│   │   ├── message_log.py      # 消息日志
│   │   └── tag.py              # 标签模型
│   ├── schemas/
│   │   ├── menu.py             # 菜单数据模型
│   │   ├── message.py          # 消息数据模型
│   │   ├── autoreply.py        # 自动回复模型
│   │   └── wechat.py           # 微信通用模型
│   ├── services/
│   │   └── wechat/
│   │       ├── token_service.py        # Token 管理
│   │       ├── menu_service.py         # 菜单服务
│   │       ├── message_service.py      # 消息处理
│   │       ├── follower_service.py     # 粉丝服务
│   │       ├── tag_service.py          # 标签服务
│   │       ├── mass_message_service.py # 群发服务
│   │       ├── autoreply_service.py    # 自动回复
│   │       └── sign_service.py         # 签名验证
│   ├── middleware/             # 中间件
│   ├── repositories/           # 数据仓储层
│   ├── tasks/                  # 异步任务
│   └── utils/                  # 工具函数
├── configs/                    # 配置文件
├── scripts/                    # 部署脚本
├── docs/                       # 文档
└── tests/                      # 测试
```

**数据库表**：

```sql
-- 粉丝表
CREATE TABLE followers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    openid VARCHAR(128) UNIQUE NOT NULL,
    nickname VARCHAR(255),
    avatar_url VARCHAR(255),
    subscribe INT DEFAULT 1,
    subscribe_time DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 标签表
CREATE TABLE tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tag_id INT UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    count INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 消息日志表
CREATE TABLE message_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    msg_id BIGINT UNIQUE,
    msg_type VARCHAR(50),
    content TEXT,
    recipient_count INT,
    sent_count INT,
    error_count INT,
    status VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

## 数据流

### 1. API 请求流程

```
请求
  ↓
Nginx (反向代理)
  ↓
usr_system (鉴权系统)
  ├─ 提取 API Key
  ├─ 验证用户身份
  ├─ 检查权限
  └─ 检查 IP 白名单
  ↓
Wechat_service (核心服务)
  ├─ 路由匹配
  ├─ 业务逻辑处理
  ├─ 数据库操作
  └─ 缓存操作
  ↓
响应返回
```

### 2. 微信消息处理流程

```
微信服务器
  ↓
POST /api/v1/wechat/callback
  ↓
签名验证 (sign_service)
  ↓
消息解析
  ├─ 文本消息
  ├─ 事件消息
  └─ 其他消息
  ↓
业务处理 (message_service)
  ├─ 自动回复
  ├─ 关键词匹配
  └─ 自定义逻辑
  ↓
响应返回
```

### 3. Token 管理流程

```
应用启动
  ↓
检查 Redis 中的 Token
  ├─ 存在且未过期 → 使用
  └─ 不存在或已过期 → 获取新 Token
  ↓
调用微信 API 获取 Token
  ↓
存储到 Redis (缓存)
  ↓
使用 Token 调用微信 API
```

## 技术选型

### 框架选择

| 组件 | 选择 | 原因 |
|------|------|------|
| Web 框架 | FastAPI | 高性能、自动文档、异步支持 |
| 服务器 | Uvicorn | ASGI 服务器、高性能 |
| ORM | SQLAlchemy | 功能完整、支持多数据库 |
| 数据验证 | Pydantic | 类型检查、自动验证 |
| 数据库 | MySQL | 稳定、广泛使用 |
| 缓存 | Redis | 高性能、支持多种数据结构 |
| 反向代理 | Nginx | 高性能、配置灵活 |

### 依赖版本

```
fastapi==0.116.0
uvicorn[standard]==0.35.0
sqlalchemy==2.0.40
pymysql==1.1.1
redis==6.0.0
pydantic==2.10.0
pydantic-settings==2.10.0
python-dotenv==1.1.0
cryptography==44.0.0
httpx==0.28.0
```

## 部署架构

### 开发环境

```
本地机器
├── Wechat_service (本地端口)
├── usr_system (本地端口)
├── MySQL (本地)
└── Redis (本地)
```

### 生产环境

```
┌─────────────────────────────────────────┐
│         互联网                           │
└────────────────┬────────────────────────┘
                 │
            ┌────▼────┐
            │ Nginx   │ (反向代理)
            │ HTTPS   │
            └────┬────┘
                 │
        ┌────────┼────────┐
        │        │        │
   ┌────▼──┐ ┌──▼───┐ ┌──▼───┐
   │ 应用  │ │ 网关 │ │ 管理 │
   │ 服务  │ │ 服务 │ │ 界面 │
   └────┬──┘ └──┬───┘ └──┬───┘
        │       │        │
        └───────┼────────┘
                │
        ┌───────┴────────┐
        │                │
    ┌───▼──┐        ┌───▼──┐
    │MySQL │        │Redis │
    └──────┘        └──────┘
```

**部署建议**：
- 使用 systemd 或容器编排工具管理服务
- 配置 Nginx 作为反向代理和负载均衡
- 启用 HTTPS/SSL 加密
- 使用环境变量管理敏感配置
- 配置防火墙规则限制访问
- 定期备份数据库和配置文件

### 容器化部署（可选）

```dockerfile
# Dockerfile 示例
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 扩展性考虑

### 水平扩展

- 多个 Wechat_service 实例
- 多个 usr_system 实例
- Nginx 负载均衡

### 垂直扩展

- 增加服务器资源
- 优化数据库查询
- 增加缓存层

### 高可用

- 数据库主从复制
- Redis 集群
- 服务健康检查
- 自动故障转移

## 安全考虑

### 认证和授权

- API Key 认证
- 权限分级（管理员/普通用户）
- IP 白名单限制

### 数据安全

- 密码加密存储
- API Key 加密
- HTTPS 传输
- SQL 注入防护

### 日志和监控

- 请求日志
- 错误日志
- 性能监控
- 安全审计

---

**最后更新**: 2026-04-26
