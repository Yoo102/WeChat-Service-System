# 数据库初始化指南

本文档说明如何初始化 WeChat Service System 的数据库。

## 概述

WeChat Service System 包含两个独立的数据库初始化脚本：

1. **Wechat_service** - 微信服务数据库初始化
2. **usr_system** - 用户鉴权系统数据库初始化

## 前置要求

- MySQL 5.7+ 已安装并运行
- Python 3.11+ 虚拟环境已激活
- 所有依赖已安装

## 初始化步骤

### 1. 创建数据库

首先创建主数据库：

```bash
mysql -u root -p -e "CREATE DATABASE wechat_service CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 2. 初始化 Wechat_service 数据库表

进入 Wechat_service 目录并运行初始化脚本：

```bash
cd Wechat_service
python scripts/init_db.py
```

**输出示例**：

```
============================================================
WeChat Service Database Initialization
============================================================

[1/3] Checking database connection...
✓ Database connection successful!

[2/3] Creating database tables...
✓ Database tables created successfully!
  Tables created: wechat_followers, wechat_tags, message_send_logs

[3/3] Initialization summary:
  - Total tables: 3
    • wechat_followers
    • wechat_tags
    • message_send_logs

============================================================
✓ Database initialization completed successfully!
============================================================
```

### 3. 初始化 usr_system 数据库表和管理员账户

进入 usr_system 目录并运行初始化脚本：

```bash
cd ../usr_system
python init_db.py
```

**输出示例**：

```
正在创建数据库表...
数据库表创建成功！

管理员账户创建成功！
用户名: admin
密码: your_admin_password

请妥善保存API Key，并修改默认密码！
```

## 数据库表说明

### Wechat_service 表

| 表名 | 说明 |
|------|------|
| `wechat_followers` | 微信公众号关注用户表 |
| `wechat_tags` | 微信标签表 |
| `message_send_logs` | 消息发送日志表 |

### usr_system 表

| 表名 | 说明 |
|------|------|
| `users` | 用户表（包含管理员账户） |
| `protected_routes` | 受保护的路由表 |

## 故障排查

### 错误：数据库连接失败

**症状**：`Database connection failed`

**解决方案**：

1. 检查 MySQL 服务是否运行
2. 验证 `.env` 文件中的数据库配置
3. 确认数据库用户有足够权限

```bash
# 检查 MySQL 服务状态
sudo systemctl status mysql

# 测试数据库连接
mysql -u root -p -e "SELECT 1;"
```

### 错误：表已存在

**症状**：`Table already exists`

**解决方案**：

如果需要重新初始化数据库，先删除现有表：

```bash
mysql -u root -p -e "DROP DATABASE wechat_service; CREATE DATABASE wechat_service CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 然后重新运行初始化脚本
cd Wechat_service
python scripts/init_db.py

cd ../usr_system
python init_db.py
```

### 错误：权限不足

**症状**：`Access denied for user`

**解决方案**：

确保数据库用户有足够权限：

```sql
GRANT ALL PRIVILEGES ON wechat_service.* TO 'your_user'@'localhost';
FLUSH PRIVILEGES;
```

## 环境变量配置

确保 `.env` 文件中的数据库配置正确：

**Wechat_service/.env**：

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/wechat_service
```

**usr_system/.env**：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=wechat_service
```

## 验证初始化

初始化完成后，可以验证数据库表是否创建成功：

```bash
# 连接到数据库
mysql -u root -p wechat_service

# 查看所有表
SHOW TABLES;

# 查看表结构
DESCRIBE wechat_followers;
DESCRIBE wechat_tags;
DESCRIBE message_send_logs;
```

## 下一步

初始化完成后，可以启动开发服务器：

```bash
# 终端 1 - 启动 Wechat_service
cd Wechat_service
uvicorn app.main:app --reload --port 8000

# 终端 2 - 启动 usr_system
cd usr_system
python app.py
```

访问以下地址查看 API 文档：

- Wechat_service: http://localhost:8000/docs
- usr_system: http://localhost:8001/docs

## 相关文档

- [开发指南](DEVELOPMENT.md) - 开发环境搭建
- [部署指南](DEPLOYMENT.md) - 生产环境部署
- [系统架构](ARCHITECTURE.md) - 系统设计和架构
