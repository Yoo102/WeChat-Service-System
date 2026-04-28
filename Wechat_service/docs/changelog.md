# Changelog

## 2026-04-12

- 创建项目初始骨架。
- 新增 FastAPI 入口、健康检查和微信回调签名校验接口。
- 新增配置模板、依赖清单、部署脚本和团队协作文档。
- 新增 MySQL 和 Redis 配置项、连接串生成属性及对应依赖。
- 新增基于 Redis 缓存的微信 access_token 获取服务。
- 将 `WECHAT_TOKEN` 和 `WECHAT_ENCODING_AES_KEY` 调整为可选配置，并从示例 `.env` 中移除。
- 新增统一的 MySQL engine/session 和 Redis client 初始化模块。
- 新增可开关的调试接口 `GET /api/v1/system/access-token`。
- 新增版本化发布目录方案、本地上传脚本和服务器部署脚本。
- 为 `deploy_release.sh` 增加失败自动回滚到上一版本的保护逻辑。
- 将发布版本示例统一为 `v0.0.1` 这类语义版本，并新增开发发布规范文档。
