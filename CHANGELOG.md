# Changelog

所有对本项目的重要更改都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
本项目遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### Added
- 初始项目结构和文档
- Wechat_service 微信公众号后端服务
- usr_system 用户鉴权和 API 网关系统
- 完整的部署和开发文档
- GitHub 工作流配置

### Changed
- 简化子项目 README 文档
- 统一项目文档结构

### Fixed
- 清理不必要的文件和缓存

## [0.1.0] - 2026-04-26

### Added
- 项目初始化
- 两个子系统的基础功能
- 完整的文档体系
- 开源许可证和贡献指南

---

## 版本说明

### Wechat_service

#### [0.1.0] - 2026-04-26
- 微信消息回调处理
- 自定义菜单管理
- 粉丝管理和同步
- 标签管理
- 群发消息功能
- 自动回复规则
- Token 管理和签名验证

### usr_system

#### [0.1.0] - 2026-04-26
- API Key 认证和授权
- 用户注册/登录/管理
- 管理员权限分级
- IP 白名单限制
- Web 管理界面
- API 网关功能
- 动态路由管理

---

## 如何更新 Changelog

在提交 PR 时，请在 Unreleased 部分添加你的更改。使用以下格式：

```markdown
### Added
- 新增功能描述

### Changed
- 修改功能描述

### Fixed
- 修复 bug 描述

### Removed
- 移除功能描述

### Deprecated
- 弃用功能描述

### Security
- 安全相关更改描述
```

发布新版本时，将 Unreleased 部分重命名为版本号和日期。

---

**最后更新**: 2026-04-26
