# 部署指南

## 目录

- [本地开发环境](#本地开发环境)
- [生产环境部署](#生产环境部署)
- [Docker 部署](#docker-部署)
- [故障排查](#故障排查)
- [监控和维护](#监控和维护)

## 本地开发环境

### 前置要求

- Python 3.11+
- MySQL 5.7+
- Redis 6.0+
- Git

### 安装步骤

#### 1. 克隆项目

```bash
git clone https://github.com/Yoo102/wechat-service-system.git
cd wechat-service-system
```

#### 2. 创建虚拟环境

**Windows**:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS**:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. 安装依赖

```bash
# 安装 Wechat_service 依赖
cd Wechat_service
pip install -r requirements/dev.txt

# 返回主目录
cd ..

# 安装 usr_system 依赖
cd usr_system
pip install -r requirements.txt
```

#### 4. 配置环境变量

**Wechat_service**:
```bash
cd Wechat_service
cp configs/.env.dev.example .env
```

编辑 `.env` 文件：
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
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/wechat_db

# Redis 配置
REDIS_URL=redis://localhost:6379/0

# 调试开关
ENABLE_DEBUG_API=true
```

**usr_system**:
```bash
cd ../usr_system
cp .env.example .env
```

编辑 `.env` 文件：
```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=wechat_service

ADMIN_USERNAME=admin
ADMIN_PASSWORD=your_admin_password

SECRET_KEY=your_secret_key_here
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

**终端 1 - 启动 Wechat_service**:
```bash
cd Wechat_service
uvicorn app.main:app --reload --port 8000
```

**终端 2 - 启动 usr_system**:
```bash
cd usr_system
python app.py
```

#### 7. 验证服务

- Wechat_service: http://localhost:8000/docs
- usr_system: http://localhost:8001/docs
- 管理界面: http://localhost:8001/

### 运行测试

```bash
cd Wechat_service
python -m pytest
```

## 生产环境部署

### 前置要求

- Ubuntu 20.04+ 或 CentOS 7+
- Python 3.11+
- MySQL 5.7+
- Redis 6.0+
- Nginx
- Supervisor 或 systemd

### 服务器准备

#### 1. 更新系统

```bash
sudo apt update && sudo apt upgrade -y
```

#### 2. 安装依赖

```bash
sudo apt install -y python3 python3-pip python3-venv nginx mysql-server redis-server
```

#### 3. 创建项目目录

```bash
sudo mkdir -p /path/to/project
sudo chown -R $USER:$USER /path/to/project
cd /path/to/project
```

**安全建议**：
- 使用非 root 用户运行应用
- 配置适当的文件权限
- 定期更新系统和依赖

### 部署步骤

#### 1. 上传项目文件

```bash
# 从本地上传
scp -r /path/to/wechat-service-system/* user@server:/path/to/project/
```

#### 2. 创建虚拟环境

```bash
cd /path/to/project
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. 安装依赖

```bash
# Wechat_service
cd Wechat_service
pip install -r requirements/prod.txt
pip install gunicorn

# usr_system
cd ../usr_system
pip install -r requirements.txt
pip install gunicorn
```

#### 4. 配置环境变量

**Wechat_service**:
```bash
cd Wechat_service
cp configs/.env.prod.example .env
nano .env  # 编辑配置
```

**usr_system**:
```bash
cd ../usr_system
cp .env.example .env
nano .env  # 编辑配置
```

**安全建议**：
- 使用强随机密钥
- 不要在版本控制中提交 .env 文件
- 限制 .env 文件的访问权限
- 定期轮换敏感凭证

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

#### 6. 初始化服务器目录结构

创建必要的目录用于存放版本、日志和上传文件：

```bash
# 创建应用根目录
APP_ROOT=/opt/wechat-service
sudo mkdir -p $APP_ROOT/{releases,logs,uploads}
sudo chown -R $USER:$USER $APP_ROOT

# 创建虚拟环境
python3 -m venv $APP_ROOT/.venv
source $APP_ROOT/.venv/bin/activate

# 升级 pip
$APP_ROOT/.venv/bin/python -m pip install --upgrade pip
```

#### 7. 配置 systemd 服务

创建 systemd 服务文件用于管理应用。详见 [Systemd 服务配置示例](../docs/systemd_service_config.md)。

**快速配置**：

**Wechat_service 服务**

创建文件 `/etc/systemd/system/wechat-service.service`：

```ini
[Unit]
Description=WeChat Service
After=network.target

[Service]
Type=notify
User=[SERVICE_USER]
Group=[SERVICE_USER]
WorkingDirectory=/opt/wechat-service/current
Environment="PATH=/opt/wechat-service/.venv/bin"
EnvironmentFile=/opt/wechat-service/.env
ExecStart=/opt/wechat-service/.venv/bin/gunicorn \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000 \
    app.main:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**usr_system 服务**

创建文件 `/etc/systemd/system/usr-system.service`：

```ini
[Unit]
Description=WeChat User System
After=network.target

[Service]
Type=simple
User=[SERVICE_USER]
Group=[SERVICE_USER]
WorkingDirectory=/opt/wechat-service/current/../usr_system
Environment="PATH=/opt/wechat-service/.venv/bin"
EnvironmentFile=/opt/wechat-service/.env
ExecStart=/opt/wechat-service/.venv/bin/gunicorn \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8001 \
    app:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启用服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable wechat-service.service usr-system.service
sudo systemctl start wechat-service.service usr-system.service
```

**完整配置说明和高级选项**，请参考 [Systemd 服务配置示例](systemd_service_config.md)。

#### 8. 配置 Nginx

配置 Nginx 作为反向代理。详见 [Nginx 反向代理配置示例](nginx_reverse_proxy_config.md)。

**快速配置**：

创建 Nginx 配置文件 `/etc/nginx/sites-available/wechat-service`：

```nginx
upstream wechat_service {
    server 127.0.0.1:8000;
}

upstream usr_system {
    server 127.0.0.1:8001;
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;

    location /api/v1 {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        client_max_body_size 10M;
    }

    location /docs {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /admin {
        proxy_pass http://usr_system;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/wechat-service /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**完整配置说明、高级选项和故障排查**，请参考 [Nginx 反向代理配置示例](nginx_reverse_proxy_config.md)。

#### 9. 配置 HTTPS（推荐）

使用 Let's Encrypt 获取免费 SSL 证书：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

自动续期：
```bash
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### 常用命令

```bash
# 查看服务状态
sudo systemctl status service-name

# 查看日志
sudo journalctl -u service-name -f

# 重启服务
sudo systemctl restart service-name

# 停止服务
sudo systemctl stop service-name

# 测试 Nginx 配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

**日志管理建议**：
- 定期轮换日志文件
- 配置日志级别
- 监控关键错误
- 保留适当的日志历史

## 故障排查

### 数据库连接失败

**症状**: `Connection refused` 或 `Access denied`

**解决方案**:
1. 检查 MySQL 服务是否运行：`sudo systemctl status mysql`
2. 验证 `.env` 中的数据库配置
3. 检查数据库用户权限：
   ```sql
   GRANT ALL PRIVILEGES ON wechat_service.* TO 'user'@'localhost';
   FLUSH PRIVILEGES;
   ```

### API Key 无效

**症状**: `401 Unauthorized`

**解决方案**:
1. 确认请求头格式：`X-API-Key: your-key`
2. 检查用户是否被禁用
3. 验证 API Key 是否正确
4. 检查 IP 白名单设置

### 微信回调失败

**症状**: 微信消息无法接收

**解决方案**:
1. 检查微信公众号配置中的 URL 和 Token
2. 确认服务器可以接收来自微信的请求
3. 查看应用日志：`sudo journalctl -u wechat-service -f`
4. 检查防火墙设置

### 性能问题

**症状**: 响应缓慢

**解决方案**:
1. 检查数据库查询性能
2. 增加 Gunicorn workers 数量
3. 启用 Redis 缓存
4. 检查服务器资源使用情况

## 监控和维护

### 日志管理

```bash
# 查看实时日志
sudo journalctl -u wechat-service -f
sudo journalctl -u usr-system -f

# 查看历史日志
sudo journalctl -u wechat-service --since "2 hours ago"

# 导出日志
sudo journalctl -u wechat-service > /tmp/wechat-service.log
```

### 备份

定期备份是生产环境的重要部分。

**备份策略**：
- 定期备份数据库
- 备份配置文件
- 备份用户上传的文件
- 测试备份恢复流程

**备份建议**：
```bash
# 备份数据库
mysqldump -u user -p database_name > backup_$(date +%Y%m%d).sql

# 备份 Redis
redis-cli BGSAVE
cp /path/to/dump.rdb /backup/dump_$(date +%Y%m%d).rdb

# 备份配置文件
tar -czf config_backup_$(date +%Y%m%d).tar.gz /path/to/config/
```

**备份存储**：
- 使用外部存储（云存储、NAS 等）
- 定期验证备份完整性
- 保留多个备份版本
- 记录备份时间和内容

### 监控

建议使用以下工具进行监控：

**指标监控**：
- Prometheus - 收集和存储指标
- Grafana - 可视化仪表板
- Node Exporter - 系统指标

**日志分析**：
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Loki - 轻量级日志聚合
- Splunk - 企业级日志分析

**错误追踪**：
- Sentry - 应用错误监控
- Rollbar - 错误和日志管理

**监控指标**：
- 应用响应时间
- 错误率和异常
- 数据库查询性能
- 缓存命中率
- 系统资源使用情况

**告警配置**：
- 设置关键指标的告警阈值
- 配置多种通知方式（邮件、Slack 等）
- 定期审查告警规则
- 记录告警历史

### 更新部署

```bash
# 1. 上传新代码
scp -r /path/to/new/code/* user@server:/path/to/project/

# 2. 安装新依赖（如有）
cd /path/to/project
source .venv/bin/activate
pip install -r requirements.txt

# 3. 重启服务
sudo systemctl restart service-name

# 4. 验证
# 检查服务状态和日志
sudo systemctl status service-name
sudo journalctl -u service-name -f
```

**更新建议**：
- 在更新前备份当前版本
- 测试新版本的兼容性
- 准备回滚方案
- 监控更新后的服务状态
- 记录更新日志

---

**最后更新**: 2026-04-26
