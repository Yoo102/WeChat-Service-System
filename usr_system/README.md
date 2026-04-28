# User System (用户鉴权系统)

微信服务号用户认证和授权系统，作为 API 网关拦截和保护后端服务的 API 访问。

## 功能特性

- API Key 认证和授权
- 用户注册/登录/管理
- 管理员权限分级
- IP 白名单限制
- 完整的 Web 管理界面
- API 网关功能（拦截后端服务请求）
- 动态路由管理

## 快速开始

详细的开发和部署说明请参考主项目文档：

- [开发指南](../docs/DEVELOPMENT.md) - 本地开发环境搭建
- [部署指南](../docs/DEPLOYMENT.md) - 生产环境部署
- [系统架构](../docs/ARCHITECTURE.md) - 系统设计和架构

## 项目结构

```
usr_system/
├── app.py                 # FastAPI 应用入口
├── routes.py              # 用户管理路由
├── gateway.py             # API 网关路由
├── auth.py                # 认证逻辑
├── models.py              # 数据库模型
├── schemas.py             # 数据验证
├── database.py            # 数据库连接
├── config.py              # 配置管理
├── static/                # Web 管理界面
│   ├── index.html         # 登录/注册页面
│   ├── dashboard.html     # 管理控制台
│   ├── css/style.css
│   └── js/
├── scripts/               # 部署脚本
└── requirements.txt       # 依赖管理
```

## 主要接口

### 用户管理

- `POST /api/users/register` - 用户注册
- `POST /api/users/login` - 用户登录
- `GET /api/users/me` - 获取当前用户信息
- `POST /api/users/admin/create` - 管理员创建用户
- `GET /api/users/admin/list` - 管理员查看所有用户
- `PUT /api/users/admin/update/{user_id}` - 管理员更新用户
- `POST /api/users/admin/regenerate-key/{user_id}` - 重新生成 API Key

### API 网关

- `GET /api/gateway/routes` - 获取路由列表
- `POST /api/gateway/routes` - 添加路由规则
- `PUT /api/gateway/routes/{route_id}` - 更新路由规则
- `DELETE /api/gateway/routes/{route_id}` - 删除路由规则

## 技术栈

- FastAPI 0.115+
- SQLAlchemy 2.0+
- MySQL
- Python 3.11+

## 许可证

MIT License - 详见主项目 LICENSE 文件
