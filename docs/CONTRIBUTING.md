# 贡献指南

感谢你对 WeChat Service System 的兴趣！我们欢迎所有形式的贡献。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [报告 Bug](#报告-bug)
- [提交功能建议](#提交功能建议)
- [提交 Pull Request](#提交-pull-request)
- [代码规范](#代码规范)
- [提交规范](#提交规范)

## 行为准则

### 我们的承诺

为了营造一个开放和欢迎的环境，我们作为贡献者和维护者承诺：

- 对所有人保持尊重和包容
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同情

### 不可接受的行为

不可接受的行为包括：

- 使用性语言或性意象
- 人身攻击或贬低性评论
- 骚扰或跟踪
- 发布他人的私人信息
- 其他不专业的行为

## 如何贡献

### 贡献方式

1. **报告 Bug** - 帮助我们发现和修复问题
2. **提交功能建议** - 建议新功能或改进
3. **改进文档** - 修复文档错误或添加说明
4. **提交代码** - 修复 Bug 或实现新功能

### 贡献流程

```
1. Fork 项目
   ↓
2. 创建功能分支
   ↓
3. 进行更改
   ↓
4. 提交更改
   ↓
5. 推送到分支
   ↓
6. 开启 Pull Request
   ↓
7. 等待审查和合并
```

## 报告 Bug

### 报告前

- 检查 [Issue 列表](https://github.com/Yoo102/wechat-service-system/issues) 是否已有相同问题
- 检查文档是否有相关说明
- 尝试在最新版本中重现问题

### 报告方式

使用 GitHub Issues 报告 Bug，包含以下信息：

**标题**: 简洁描述问题

**描述**:
```markdown
## 问题描述
简洁描述问题是什么。

## 复现步骤
1. 第一步
2. 第二步
3. ...

## 预期行为
应该发生什么。

## 实际行为
实际发生了什么。

## 环境信息
- OS: [e.g. Windows 10, Ubuntu 20.04]
- Python: [e.g. 3.11.0]
- FastAPI: [e.g. 0.116.0]

## 错误日志
```
粘贴相关的错误日志或堆栈跟踪
```

## 其他信息
任何其他相关信息。
```

## 提交功能建议

### 建议前

- 检查 [Issue 列表](https://github.com/Yoo102/wechat-service-system/issues) 是否已有相同建议
- 考虑建议是否符合项目范围

### 建议方式

使用 GitHub Issues 提交功能建议，包含以下信息：

**标题**: 简洁描述功能

**描述**:
```markdown
## 功能描述
清晰描述你想要的功能。

## 使用场景
描述这个功能的使用场景。

## 建议的实现
（可选）描述你认为应该如何实现。

## 其他信息
任何其他相关信息。
```

## 提交 Pull Request

### 准备工作

1. **Fork 项目**
   ```bash
   # 在 GitHub 上点击 Fork 按钮
   ```

2. **克隆你的 Fork**
   ```bash
   git clone https://github.com/your-username/wechat-service-system.git
   cd wechat-service-system
   ```

3. **添加上游仓库**
   ```bash
   git remote add upstream https://github.com/original-owner/wechat-service-system.git
   ```

4. **创建功能分支**
   ```bash
   git checkout -b feature/your-feature-name
   ```

### 开发

1. **安装开发依赖**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/macOS
   # 或
   .venv\Scripts\Activate.ps1  # Windows

   pip install -r requirements/dev.txt
   ```

2. **进行更改**
   - 遵循代码规范
   - 添加测试
   - 更新文档

3. **运行测试**
   ```bash
   pytest
   ```

4. **格式化代码**
   ```bash
   black .
   ruff check .
   ```

### 提交更改

1. **提交代码**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   ```

2. **同步上游**
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

3. **推送到你的 Fork**
   ```bash
   git push origin feature/your-feature-name
   ```

4. **开启 Pull Request**
   - 在 GitHub 上打开 Pull Request
   - 填写 PR 模板
   - 等待审查

### Pull Request 模板

```markdown
## 描述
简洁描述这个 PR 的目的。

## 相关 Issue
关闭 #123

## 更改类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 文档更新
- [ ] 代码重构
- [ ] 性能优化

## 更改清单
- [ ] 我已阅读贡献指南
- [ ] 我的代码遵循项目的代码风格
- [ ] 我已添加测试来覆盖我的更改
- [ ] 我已更新相关文档
- [ ] 我的更改不会产生新的警告

## 测试
描述你如何测试这些更改。

## 截图（如适用）
添加相关截图。

## 其他信息
任何其他相关信息。
```

## 代码规范

### Python 代码风格

遵循 PEP 8 规范：

```python
# 好的例子
def get_user_by_id(user_id: int) -> Optional[User]:
    """获取用户信息。

    Args:
        user_id: 用户 ID

    Returns:
        User 对象或 None
    """
    user = db.query(User).filter(User.id == user_id).first()
    return user

# 不好的例子
def getUserById(userId):
    user=db.query(User).filter(User.id==userId).first()
    return user
```

### 命名规范

| 类型 | 规范 | 示例 |
|------|------|------|
| 模块 | snake_case | `user_service.py` |
| 类 | PascalCase | `UserService` |
| 函数 | snake_case | `get_user_by_id` |
| 常量 | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| 私有 | 前缀下划线 | `_internal_method` |

### 类型注解

所有函数都应该有类型注解：

```python
from typing import Optional, List
from models import User

def get_users(limit: int = 10) -> List[User]:
    """获取用户列表。"""
    pass

def get_user_by_id(user_id: int) -> Optional[User]:
    """获取用户信息。"""
    pass
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def create_user(username: str, email: str) -> User:
    """创建新用户。

    Args:
        username: 用户名
        email: 邮箱地址

    Returns:
        创建的 User 对象

    Raises:
        ValueError: 用户名或邮箱已存在
    """
    pass
```

### 测试

- 为新功能编写测试
- 测试覆盖率应 ≥ 80%
- 使用有意义的测试名称

```python
def test_create_user_success():
    """测试成功创建用户。"""
    user = create_user("testuser", "test@example.com")
    assert user.username == "testuser"
    assert user.email == "test@example.com"

def test_create_user_duplicate_username():
    """测试创建重复用户名的用户。"""
    create_user("testuser", "test1@example.com")
    with pytest.raises(ValueError):
        create_user("testuser", "test2@example.com")
```

## 提交规范

使用 Conventional Commits 规范：

```
<type>(<scope>): <subject>

<body>

<footer>
```

### 类型

- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码风格调整（不影响功能）
- `refactor`: 代码重构
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建、依赖等

### 范围

可选，指定影响的模块：

- `menu`: 菜单管理
- `followers`: 粉丝管理
- `tags`: 标签管理
- `messages`: 消息管理
- `auth`: 认证系统
- `gateway`: API 网关

### 主题

- 使用祈使句（"add" 而不是 "added"）
- 不要大写首字母
- 不要以句号结尾
- 限制在 50 个字符以内

### 示例

```
feat(menu): add custom menu management API

- Add POST /api/v1/wechat/menu endpoint
- Add GET /api/v1/wechat/menu endpoint
- Add DELETE /api/v1/wechat/menu endpoint
- Add menu validation schema

Closes #123
```

```
fix(auth): fix API key validation issue

The API key validation was not properly checking the key format.
This fix ensures that only valid API keys are accepted.

Fixes #456
```

```
docs: update deployment guide

- Add Docker deployment section
- Update systemd configuration
- Add troubleshooting section
```

## 审查流程

### 审查标准

PR 需要满足以下条件才能被合并：

- [ ] 代码遵循项目规范
- [ ] 包含相关测试
- [ ] 测试通过
- [ ] 文档已更新
- [ ] 至少一个维护者审查通过

### 反馈

- 保持尊重和建设性
- 提供具体的改进建议
- 解释为什么需要更改

## 许可证

通过贡献，你同意你的贡献将在 MIT 许可证下发布。

## 联系方式

- 提交 Issue: [GitHub Issues](https://github.com/Yoo102/wechat-service-system/issues)
- 讨论: [GitHub Discussions](https://github.com/Yoo102/wechat-service-system/discussions)

---

感谢你的贡献！🎉

**最后更新**: 2026-04-26
