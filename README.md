# WeChat Service System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-green.svg)](https://fastapi.tiangolo.com/)

一个完整的微信公众号后端服务系统，包含微信服务核心模块和用户鉴权网关。

## 📋 目录

- [项目简介](#项目简介)
- [系统架构](#系统架构)
- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [技术栈](#技术栈)
- [文档](#文档)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

## 项目简介

WeChat Service System 是一个企业级的微信公众号后端服务解决方案，由两个独立的子系统组成：

1. **Wechat_service** - 微信公众号核心服务
   - 提供完整的微信公众号管理功能
   - 包括菜单、粉丝、消息、标签、自动回复等功能
   - 基于 FastAPI 框架，支持 MySQL 和 Redis

2. **usr_system** - 用户鉴权和 API 网关
   - 提供 API Key 认证和授权
   - 作为网关拦截和保护后端服务
   - 包含完整的 Web 管理界面
   - 支持 IP 白名单限制

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     外部请求                                 │
└────────────────────────┬────────────────────────────────────┘
                         │
                    ┌────▼────┐
                    │  Nginx   │
                    └────┬────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
   ┌────▼────┐      ┌────▼────┐     ┌────▼────┐
   │ 80端口  │      │ 81端口  │     │ 8001端口│
   │ (网关)  │      │(管理界面)│     │(应用)   │
   └────┬────┘      └────┬────┘     └────┬────┘
        │                │                │
        │           ┌────▼────┐           │
        │           │usr_system│◄─────────┘
        │           │(鉴权系统)│
        │           └────┬────┘
        │                │
        │           ┌────▼────┐
        └──────────►│Wechat_  │
                    │service  │
                    │(核心服务)│
                    └────┬────┘
                         │
                    ┌────▼────┐
                    │ MySQL   │
                    │ Redis   │
                    └─────────┘
```

### 数据流

1. **API 请求流程**
   - 外部请求 → Nginx (80端口) → usr_system (8001) → 验证 API Key
   - 验证通过 → Wechat_service (8000) → 处理业务逻辑
   - 返回响应

2. **管理界面流程**
   - 管理员访问 → Nginx (81端口) → usr_system Web界面
   - 用户管理、路由配置等操作

## 功能特性

### Wechat_service 功能

- ✅ 微信消息回调处理
- ✅ 自定义菜单管理（创建、查询、删除）
- ✅ 粉丝管理和同步
- ✅ 标签管理和分组
- ✅ 群发消息（文本、图片、图文）
- ✅ 自动回复规则
- ✅ Token 管理和签名验证
- ✅ 健康检查和系统调试接口

### usr_system 功能

- ✅ API Key 认证和授权
- ✅ 用户注册/登录/管理
- ✅ 管理员权限分级
- ✅ IP 白名单限制
- ✅ 完整的 Web 管理界面
- ✅ API 网关功能
- ✅ 动态路由管理

## 快速开始

### 前置要求

- Python 3.11+
- MySQL 5.7+
- Redis 6.0+
- Nginx (生产环境)

### 本地开发

#### 1. 克隆项目

```bash
git clone https://github.com/Yoo102/wechat-service-system.git
cd wechat-service-system
```

#### 2. 创建虚拟环境

```bash
# Windows
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/macOS
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. 安装依赖

```bash
# 安装 Wechat_service 依赖
cd Wechat_service
pip install -r requirements/dev.txt

# 安装 usr_system 依赖
cd ../usr_system
pip install -r requirements.txt
```

#### 4. 配置环境变量

```bash
# Wechat_service
cd Wechat_service
cp configs/.env.dev.example .env
# 编辑 .env 文件，填入实际配置

# usr_system
cd ../usr_system
cp .env.example .env
# 编辑 .env 文件，填入实际配置
```

#### 5. 初始化数据库

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE wechat_service CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 初始化 Wechat_service 数据库表
cd Wechat_service
python scripts/init_db.py

# 初始化 usr_system 数据库表和管理员账户
cd ../usr_system
python init_db.py
```

#### 6. 启动服务

```bash
# 终端1：启动 Wechat_service (8000端口)
cd Wechat_service
uvicorn app.main:app --reload

# 终端2：启动 usr_system (8001端口)
cd usr_system
python app.py
```

#### 7. 访问应用

- Wechat_service API 文档: http://localhost:8000/docs
- usr_system Web 界面: http://localhost:8001/
- usr_system API 文档: http://localhost:8001/docs

## 项目结构

```
wechat-service-system/
├── README.md                          # 项目文档
├── LICENSE                            # 开源协议
├── .gitignore                         # Git 忽略规则
├── CHANGELOG.md                       # 变更记录
│
├── Wechat_service/                    # 微信服务子项目
│   ├── README.md                      # 子项目说明
│   ├── pyproject.toml                 # 项目配置
│   ├── app/                           # 应用代码
│   │   ├── api/                       # API 路由
│   │   ├── core/                      # 核心配置
│   │   ├── models/                    # 数据库模型
│   │   ├── schemas/                   # 数据验证
│   │   ├── services/                  # 业务逻辑
│   │   └── main.py                    # 应用入口
│   ├── configs/                       # 配置文件
│   ├── scripts/                       # 部署脚本
│   ├── docs/                          # 项目文档
│   ├── tests/                         # 测试用例
│   └── requirements/                  # 依赖管理
│
├── usr_system/                        # 用户鉴权子项目
│   ├── README.md                      # 子项目说明
│   ├── requirements.txt               # 依赖管理
│   ├── app.py                         # 应用入口
│   ├── routes.py                      # 用户管理路由
│   ├── gateway.py                     # API 网关路由
│   ├── auth.py                        # 认证逻辑
│   ├── models.py                      # 数据库模型
│   ├── schemas.py                     # 数据验证
│   ├── database.py                    # 数据库连接
│   ├── config.py                      # 配置管理
│   ├── static/                        # Web 管理界面
│   │   ├── index.html                 # 登录/注册页面
│   │   ├── dashboard.html             # 管理控制台
│   │   ├── css/style.css
│   │   └── js/
│   ├── scripts/                       # 部署脚本
│   └── docs/                          # 项目文档
│
└── docs/                              # 主项目文档
    ├── ARCHITECTURE.md                # 系统架构详解
    ├── DEPLOYMENT.md                  # 部署指南
    ├── DEVELOPMENT.md                 # 开发指南
    └── CONTRIBUTING.md                # 贡献指南
```

## 技术栈

### 后端框架

- **FastAPI** 0.116+ - 现代化 Python Web 框架
- **Uvicorn** 0.35+ - ASGI 服务器
- **Pydantic** 2.10+ - 数据验证

### 数据库

- **MySQL** 5.7+ - 关系型数据库
- **SQLAlchemy** 2.0+ - ORM 框架
- **Redis** 6.0+ - 缓存和会话存储

### 其他

- **Nginx** - 反向代理和负载均衡
- **Gunicorn** - WSGI 应用服务器
- **systemd** - 服务管理

## 文档

### 主项目文档

- [系统架构](docs/ARCHITECTURE.md) - 详细的系统设计和架构说明
- [部署指南](docs/DEPLOYMENT.md) - 本地开发和生产环境部署步骤
- [开发指南](docs/DEVELOPMENT.md) - 开发环境搭建和代码规范
- [数据库初始化](docs/DATABASE_INITIALIZATION.md) - 数据库初始化指南
- [贡献指南](docs/CONTRIBUTING.md) - 项目贡献流程和规范

### 子项目文档

- [Wechat_service](Wechat_service/README.md) - 微信服务模块说明
- [usr_system](usr_system/README.md) - 鉴权系统模块说明

### 部署配置示例

- [Systemd 服务配置](docs/systemd_service_config.md) - 完整的 systemd 服务配置示例
- [Nginx 反向代理配置](docs/nginx_reverse_proxy_config.md) - 完整的 Nginx 配置示例

### API 文档

- [自动回复 API](Wechat_service/docs/autoreply_api.md) - 自动回复功能 API 文档
- [粉丝管理 API](Wechat_service/docs/followers_api.md) - 粉丝管理功能 API 文档
- [消息发送 API](Wechat_service/docs/message_send_api.md) - 消息发送功能 API 文档
- [自定义菜单 API](Wechat_service/docs/wechat_custom_menu_api.md) - 自定义菜单功能 API 文档
- [标签和群发 API](Wechat_service/docs/wechat_tags_and_mass_messages_api.md) - 标签和群发功能 API 文档
- [安全指南](Wechat_service/docs/security.md) - 安全最佳实践
- [变更记录](Wechat_service/docs/changelog.md) - 项目版本历史

### 在线 API 文档

- Wechat_service API: `http://localhost:8000/docs`
- usr_system API: `http://localhost:8001/docs`

## 贡献指南

我们欢迎所有形式的贡献！请参考 [CONTRIBUTING.md](docs/CONTRIBUTING.md) 了解详细信息。

### 贡献流程

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 代码规范

- 使用 Python 3.11+ 特性
- 遵循 PEP 8 代码风格
- 编写单元测试
- 添加文档字符串

## 常见问题

### Q: 如何修改微信公众号配置？

A: 编辑 `Wechat_service/.env` 文件中的配置。详见 [开发指南](docs/DEVELOPMENT.md)。

### Q: 如何添加新的 API 用户？

A: 使用 usr_system 的管理界面或 API。详见 [开发指南](docs/DEVELOPMENT.md) 中的 API 文档。

### Q: 如何启用 IP 白名单？

A: 在 usr_system 管理界面中编辑用户，启用 IP 白名单并添加允许的 IP 地址。

### Q: 生产环境如何部署？

A: 详见 [部署指南](docs/DEPLOYMENT.md)。

## 故障排查

### 数据库连接失败

- 检查 MySQL 服务是否运行
- 验证 `.env` 中的数据库配置
- 确认数据库用户有足够权限

### API Key 无效

- 确认请求头格式：`X-API-Key: your-key`
- 检查用户是否被禁用
- 验证 API Key 是否正确

### 微信回调失败

- 检查微信公众号配置中的 URL 和 Token
- 确认服务器可以接收来自微信的请求
- 查看应用日志了解详细错误信息

更多故障排查信息见 [部署指南](docs/DEPLOYMENT.md)。

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 安全

如果您发现了安全漏洞，请参考 [SECURITY.md](SECURITY.md) 了解如何私密地报告问题。

## 联系方式

- 提交 Issue: [GitHub Issues](https://github.com/Yoo102/wechat-service-system/issues)
- 讨论: [GitHub Discussions](https://github.com/Yoo102/wechat-service-system/discussions)

## 致谢

感谢所有贡献者和使用者的支持！

---

**最后更新**: 2026-04-26
