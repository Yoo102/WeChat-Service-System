# 安全政策

## 报告安全漏洞

如果您发现了安全漏洞，请**不要**在公开的 GitHub Issues 中报告。

### 如何报告

请通过以下方式私密地报告安全问题：

1. **发送电子邮件** 至项目维护者（如果有公开的安全联系方式）
2. **使用 GitHub 的私密漏洞报告功能**：
   - 访问项目的 Security 标签
   - 点击 "Report a vulnerability"
   - 填写漏洞详情

### 报告内容应包括

- 漏洞的详细描述
- 受影响的版本
- 复现步骤
- 潜在的影响
- 建议的修复方案（如有）

## 安全更新

我们致力于及时修复安全漏洞。一旦收到安全报告，我们将：

1. 确认漏洞的有效性
2. 评估漏洞的严重程度
3. 开发修复方案
4. 发布安全更新
5. 公开披露漏洞信息（在修复发布后）

## 支持的版本

| 版本 | 支持状态 | 安全更新 |
|------|--------|--------|
| 0.1.x | 当前 | ✅ 是 |
| 0.0.x | 已过期 | ❌ 否 |

## 安全最佳实践

### 部署时

- ✅ 使用强密码和 API Key
- ✅ 启用 HTTPS/TLS
- ✅ 配置防火墙规则
- ✅ 定期更新依赖
- ✅ 启用日志记录和监控
- ✅ 定期备份数据库
- ✅ 使用非 root 用户运行应用

### 开发时

- ✅ 不要在代码中硬编码敏感信息
- ✅ 使用环境变量管理配置
- ✅ 验证所有用户输入
- ✅ 使用参数化查询防止 SQL 注入
- ✅ 实施适当的访问控制
- ✅ 定期进行安全审计
- ✅ 使用依赖安全扫描工具

### 依赖管理

- ✅ 定期更新依赖
- ✅ 使用 `pip-audit` 或 `safety` 检查已知漏洞
- ✅ 避免使用已弃用的依赖
- ✅ 锁定关键依赖的版本

## 已知问题

目前没有已知的安全问题。

## 安全相关资源

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python 安全最佳实践](https://python.readthedocs.io/en/latest/library/security_warnings.html)
- [FastAPI 安全文档](https://fastapi.tiangolo.com/tutorial/security/)
- [SQLAlchemy 安全](https://docs.sqlalchemy.org/en/20/faq/security.html)

## 联系方式

- GitHub Issues: [Report a bug](https://github.com/Yoo102/wechat-service-system/issues)
- 安全漏洞: 使用 GitHub 的私密漏洞报告功能

---

**最后更新**: 2026-04-26
