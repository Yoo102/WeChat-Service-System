# 安全文档

## 1. 配置安全

- `.env`、`.env.prod` 不进入交付包中的公开目录
- 仓库外发时只提供 `*.example` 模板
- 服务器上的 `.env.prod` 单独保存在 `shared/`
- MySQL 和 Redis 密码不得写入业务代码、截图或日志

## 2. 微信接口安全

- 接入微信服务器回调后，需补充 `WECHAT_TOKEN` 并开启签名校验
- 开启安全模式后，需补充 `WECHAT_ENCODING_AES_KEY` 并实现消息体解密和签名校验
- access_token 不在日志中输出
- `ENABLE_DEBUG_API` 在线上默认保持 `false`，避免通过 HTTP 暴露 `access_token`

## 3. 发布安全

- 生产环境只开放必要端口
- 使用非 root 用户运行 Python 服务
- 通过 Nginx 暴露公网访问，应用仅监听内网地址

## 4. 日志安全

- 错误日志保留堆栈，便于排查
- 敏感字段做脱敏
- 日志目录独立存放并定期归档
