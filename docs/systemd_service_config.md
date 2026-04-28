# Systemd 服务配置示例

## Wechat_service 服务配置

创建文件 `/etc/systemd/system/wechat-service.service`：

```ini
[Unit]
Description=WeChat Service
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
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

## usr_system 服务配置

创建文件 `/etc/systemd/system/usr-system.service`：

```ini
[Unit]
Description=WeChat User System
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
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

## 配置说明

### [Unit] 部分

- **Description**: 服务描述
- **After=network.target**: 在网络启动后启动此服务

### [Service] 部分

| 参数 | 说明 | 示例 |
|------|------|------|
| `Type` | 服务类型 | `notify` 或 `simple` |
| `User` | 运行用户 | `www-data` |
| `Group` | 运行用户组 | `www-data` |
| `WorkingDirectory` | 工作目录 | `/opt/wechat-service/current` |
| `Environment` | 环境变量 | `PATH=/opt/wechat-service/.venv/bin` |
| `EnvironmentFile` | 环境变量文件 | `/opt/wechat-service/.env` |
| `ExecStart` | 启动命令 | Gunicorn 启动命令 |
| `Restart` | 重启策略 | `always` 表示总是重启 |
| `RestartSec` | 重启延迟 | 10 秒 |

### [Install] 部分

- **WantedBy=multi-user.target**: 在多用户模式下启动

## 常用命令

### 启用服务

```bash
# 重新加载 systemd 配置
sudo systemctl daemon-reload

# 启用服务（开机自启）
sudo systemctl enable wechat-service.service
sudo systemctl enable usr-system.service

# 启动服务
sudo systemctl start wechat-service.service
sudo systemctl start usr-system.service
```

### 查看服务状态

```bash
# 查看服务状态
sudo systemctl status wechat-service.service
sudo systemctl status usr-system.service

# 查看实时日志
sudo journalctl -u wechat-service.service -f
sudo journalctl -u usr-system.service -f

# 查看历史日志
sudo journalctl -u wechat-service.service --since "2 hours ago"
```

### 管理服务

```bash
# 重启服务
sudo systemctl restart wechat-service.service
sudo systemctl restart usr-system.service

# 停止服务
sudo systemctl stop wechat-service.service
sudo systemctl stop usr-system.service

# 禁用服务（取消开机自启）
sudo systemctl disable wechat-service.service
sudo systemctl disable usr-system.service
```

## 安全建议

1. **使用非 root 用户**：使用 `www-data` 或其他非 root 用户运行服务
2. **限制文件权限**：确保 `.env` 文件只有服务用户可读
3. **监控日志**：定期检查服务日志以发现问题
4. **自动重启**：配置 `Restart=always` 以确保服务故障时自动重启
5. **资源限制**：可以添加 `LimitNOFILE` 等参数限制资源使用

## 高级配置

### 添加资源限制

```ini
[Service]
# 限制最大打开文件数
LimitNOFILE=65535

# 限制最大进程数
LimitNPROC=65535

# 限制内存使用（可选）
MemoryLimit=2G
```

### 添加依赖关系

```ini
[Unit]
# 在 MySQL 和 Redis 启动后启动
After=mysql.service redis.service
Requires=mysql.service redis.service
```

### 添加启动前检查

```ini
[Service]
# 启动前执行的命令
ExecStartPre=/opt/wechat-service/.venv/bin/python -m alembic upgrade head

# 停止前执行的命令
ExecStopPost=/bin/bash -c 'echo "Service stopped at $(date)" >> /var/log/wechat-service.log'
```

## 故障排查

### 服务无法启动

**检查步骤**：
1. 查看错误日志：`sudo journalctl -u wechat-service.service -n 50`
2. 检查工作目录是否存在：`ls -la /opt/wechat-service/current`
3. 检查环境变量文件：`cat /opt/wechat-service/.env`
4. 检查虚拟环境：`ls -la /opt/wechat-service/.venv/bin/gunicorn`

### 服务频繁重启

**检查步骤**：
1. 查看日志找出重启原因：`sudo journalctl -u wechat-service.service -f`
2. 检查依赖服务是否正常：`sudo systemctl status mysql.service redis.service`
3. 检查磁盘空间：`df -h`
4. 检查内存使用：`free -h`

### 权限问题

**检查步骤**：
1. 检查文件所有者：`ls -la /opt/wechat-service/`
2. 修改所有者：`sudo chown -R www-data:www-data /opt/wechat-service/`
3. 修改权限：`sudo chmod 755 /opt/wechat-service/`
