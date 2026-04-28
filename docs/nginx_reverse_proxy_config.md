# Nginx 反向代理配置示例

## 完整配置文件

创建文件 `/etc/nginx/sites-available/wechat-service`：

```nginx
# 上游服务器定义
upstream wechat_service {
    server 127.0.0.1:8000;
}

upstream usr_system {
    server 127.0.0.1:8001;
}

# HTTP 重定向到 HTTPS
server {
    listen 80;
    server_name your-domain.com;

    # 重定向所有 HTTP 请求到 HTTPS
    return 301 https://$server_name$request_uri;
}

# HTTPS 服务器配置
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    # SSL 证书配置（使用 Let's Encrypt）
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # SSL 安全配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # 安全头部
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # 日志配置
    access_log /var/log/nginx/wechat-service-access.log;
    error_log /var/log/nginx/wechat-service-error.log;

    # 请求体大小限制
    client_max_body_size 10M;

    # 超时配置
    proxy_connect_timeout 60s;
    proxy_send_timeout 60s;
    proxy_read_timeout 60s;

    # ============================================
    # API 网关 (usr_system)
    # ============================================
    location /api/gateway {
        proxy_pass http://usr_system;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $server_name;
        proxy_set_header X-Forwarded-Port $server_port;

        # 缓冲配置
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }

    # ============================================
    # 管理界面 (usr_system)
    # ============================================
    location /admin {
        proxy_pass http://usr_system;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $server_name;
        proxy_set_header X-Forwarded-Port $server_port;

        # 缓冲配置
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;
    }

    # ============================================
    # 微信服务 API (Wechat_service)
    # ============================================
    location /api/v1 {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $server_name;
        proxy_set_header X-Forwarded-Port $server_port;

        # 缓冲配置
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 8 4k;

        # 增加请求体大小限制
        client_max_body_size 10M;
    }

    # ============================================
    # 微信回调接口
    # ============================================
    location /api/v1/wechat/callback {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 禁用缓冲以支持长连接
        proxy_buffering off;
    }

    # ============================================
    # API 文档 (Swagger UI)
    # ============================================
    location /docs {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 缓存 API 文档
        expires 1h;
    }

    # ============================================
    # API 文档 (ReDoc)
    # ============================================
    location /redoc {
        proxy_pass http://wechat_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 缓存 API 文档
        expires 1h;
    }

    # ============================================
    # 健康检查
    # ============================================
    location /health {
        proxy_pass http://wechat_service/api/v1/health;
        proxy_set_header Host $host;
        access_log off;
    }

    # ============================================
    # 静态文件（如果需要）
    # ============================================
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2|ttf|eot)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # ============================================
    # 根路径
    # ============================================
    location / {
        # 重定向到 API 文档
        return 301 /docs;
    }
}
```

## 配置说明

### 上游服务器

```nginx
upstream wechat_service {
    server 127.0.0.1:8000;
}
```

定义后端服务器地址和端口。

### SSL 配置

```nginx
ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
```

指定 SSL 证书和密钥文件位置。

### 代理头部

| 头部 | 说明 |
|------|------|
| `Host` | 原始请求的主机名 |
| `X-Real-IP` | 客户端真实 IP |
| `X-Forwarded-For` | 客户端 IP 链 |
| `X-Forwarded-Proto` | 原始请求协议（HTTP/HTTPS） |
| `X-Forwarded-Host` | 原始请求主机名 |
| `X-Forwarded-Port` | 原始请求端口 |

### 缓冲配置

```nginx
proxy_buffering on;
proxy_buffer_size 4k;
proxy_buffers 8 4k;
```

配置代理缓冲以提高性能。

## 启用配置

```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/wechat-service /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

## 常用命令

```bash
# 测试配置文件
sudo nginx -t

# 重新加载配置（不中断连接）
sudo systemctl reload nginx

# 重启 Nginx
sudo systemctl restart nginx

# 查看 Nginx 状态
sudo systemctl status nginx

# 查看 Nginx 日志
sudo tail -f /var/log/nginx/wechat-service-access.log
sudo tail -f /var/log/nginx/wechat-service-error.log
```

## 安全建议

1. **启用 HTTPS**：使用 SSL/TLS 加密所有通信
2. **安全头部**：添加 `Strict-Transport-Security` 等安全头部
3. **限制请求体大小**：防止大文件上传攻击
4. **配置超时**：防止慢速攻击
5. **监控日志**：定期检查访问日志和错误日志
6. **限制并发连接**：可以添加 `limit_conn` 限制并发连接数

## 高级配置

### 添加速率限制

```nginx
# 定义速率限制区域
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

# 在 location 中应用
location /api/v1 {
    limit_req zone=api_limit burst=20 nodelay;
    proxy_pass http://wechat_service;
}
```

### 添加负载均衡

```nginx
upstream wechat_service {
    server 127.0.0.1:8000 weight=1;
    server 127.0.0.1:8001 weight=1;
    keepalive 32;
}
```

### 添加缓存

```nginx
# 定义缓存路径
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=api_cache:10m max_size=1g inactive=60m;

# 在 location 中应用
location /api/v1 {
    proxy_cache api_cache;
    proxy_cache_valid 200 10m;
    proxy_cache_key "$scheme$request_method$host$request_uri";
    add_header X-Cache-Status $upstream_cache_status;
    proxy_pass http://wechat_service;
}
```

## 故障排查

### Nginx 无法启动

```bash
# 检查配置文件
sudo nginx -t

# 查看错误日志
sudo tail -f /var/log/nginx/error.log
```

### 后端服务无法连接

```bash
# 检查后端服务是否运行
sudo systemctl status wechat-service.service

# 检查端口是否监听
sudo netstat -tlnp | grep 8000
```

### 性能问题

```bash
# 查看 Nginx 进程
ps aux | grep nginx

# 查看连接数
netstat -an | grep ESTABLISHED | wc -l

# 查看 Nginx 统计
sudo systemctl status nginx
```
