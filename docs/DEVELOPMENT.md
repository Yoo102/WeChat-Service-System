# 开发指南

## 目录

- [开发环境搭建](#开发环境搭建)
- [项目结构](#项目结构)
- [代码规范](#代码规范)
- [测试指南](#测试指南)
- [常见任务](#常见任务)

## 开发环境搭建

### 前置要求

- Python 3.11+
- MySQL 5.7+
- Redis 6.0+
- Git
- IDE (推荐 PyCharm 或 VS Code)

### 快速开始

#### 1. 克隆项目

```bash
git clone https://github.com/Yoo102/wechat-service-system.git
cd wechat-service-system
```

#### 2. 创建虚拟环境

```bash
# Windows
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux/macOS
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. 安装开发依赖

```bash
# Wechat_service
cd Wechat_service
pip install -r requirements/dev.txt

# usr_system
cd ../usr_system
pip install -r requirements.txt
pip install pytest pytest-cov black ruff
```

#### 4. 配置环境变量

```bash
# Wechat_service
cd Wechat_service
cp configs/.env.dev.example .env

# usr_system
cd ../usr_system
cp .env.example .env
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

#### 6. 启动开发服务器

```bash
# 终端 1 - Wechat_service
cd Wechat_service
uvicorn app.main:app --reload --port 8000

# 终端 2 - usr_system
cd usr_system
python app.py
```

### IDE 配置

#### PyCharm

1. 打开项目
2. 设置 Python 解释器：`Settings → Project → Python Interpreter`
3. 选择虚拟环境 `.venv`
4. 配置运行配置：
   - 创建 `Wechat_service` 配置：`Module: uvicorn, Parameters: app.main:app --reload`
   - 创建 `usr_system` 配置：`Module: app, Parameters: (空)`

#### VS Code

1. 安装 Python 扩展
2. 选择虚拟环境作为解释器
3. 创建 `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Wechat_service",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": ["app.main:app", "--reload"],
      "cwd": "${workspaceFolder}/Wechat_service"
    },
    {
      "name": "usr_system",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/usr_system/app.py"
    }
  ]
}
```

## 项目结构

### Wechat_service 结构

```
Wechat_service/
├── app/
│   ├── api/                    # API 路由
│   │   ├── router.py           # 路由汇总
│   │   └── v1/                 # v1 版本 API
│   │       ├── health.py       # 健康检查
│   │       ├── system.py       # 系统接口
│   │       ├── wechat_*.py     # 微信相关接口
│   │       └── __init__.py
│   ├── core/                   # 核心模块
│   │   ├── config.py           # 配置管理
│   │   ├── database.py         # 数据库连接
│   │   ├── cache.py            # Redis 缓存
│   │   ├── logger.py           # 日志配置
│   │   ├── security.py         # 安全相关
│   │   └── __init__.py
│   ├── models/                 # 数据库模型
│   │   ├── follower.py
│   │   ├── message_log.py
│   │   ├── tag.py
│   │   └── __init__.py
│   ├── schemas/                # 数据验证模型
│   │   ├── menu.py
│   │   ├── message.py
│   │   ├── autoreply.py
│   │   ├── wechat.py
│   │   └── __init__.py
│   ├── services/               # 业务逻辑
│   │   ├── wechat/
│   │   │   ├── token_service.py
│   │   │   ├── menu_service.py
│   │   │   ├── message_service.py
│   │   │   ├── follower_service.py
│   │   │   ├── tag_service.py
│   │   │   ├── mass_message_service.py
│   │   │   ├── autoreply_service.py
│   │   │   ├── sign_service.py
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── middleware/             # 中间件
│   ├── repositories/           # 数据仓储层
│   ├── tasks/                  # 异步任务
│   ├── utils/                  # 工具函数
│   ├── main.py                 # 应用入口
│   └── __init__.py
├── configs/                    # 配置文件
├── scripts/                    # 部署脚本
├── docs/                       # 文档
├── tests/                      # 测试
├── requirements/               # 依赖
├── pyproject.toml              # 项目配置
└── README.md
```

### usr_system 结构

```
usr_system/
├── app.py                      # FastAPI 应用入口
├── routes.py                   # 用户管理路由
├── gateway.py                  # API 网关路由
├── auth.py                     # 认证逻辑
├── models.py                   # 数据库模型
├── schemas.py                  # 数据验证
├── database.py                 # 数据库连接
├── config.py                   # 配置管理
├── init_db.py                  # 数据库初始化
├── static/                     # Web 管理界面
│   ├── index.html
│   ├── dashboard.html
│   ├── css/style.css
│   └── js/
├── scripts/                    # 部署脚本
├── requirements.txt            # 依赖
└── README.md
```

## 代码规范

### Python 代码风格

遵循 PEP 8 规范，使用 `black` 和 `ruff` 进行检查。

#### 格式化代码

```bash
# 使用 black 格式化
black Wechat_service/app
black usr_system

# 使用 ruff 检查
ruff check Wechat_service/app
ruff check usr_system
```

#### 命名规范

- 模块名：小写，用下划线分隔 (`user_service.py`)
- 类名：PascalCase (`UserService`)
- 函数名：snake_case (`get_user_by_id`)
- 常量名：UPPER_SNAKE_CASE (`MAX_RETRIES`)
- 私有方法：前缀下划线 (`_internal_method`)

#### 文档字符串

使用 Google 风格的文档字符串：

```python
def get_user_by_id(user_id: int) -> User:
    """获取用户信息。

    Args:
        user_id: 用户 ID

    Returns:
        User 对象

    Raises:
        ValueError: 用户不存在
    """
    pass
```

#### 类型注解

所有函数都应该有类型注解：

```python
from typing import Optional, List
from models import User

def get_users(limit: int = 10, offset: int = 0) -> List[User]:
    """获取用户列表。"""
    pass

def get_user_by_id(user_id: int) -> Optional[User]:
    """获取用户信息。"""
    pass
```

### 提交规范

使用 Conventional Commits 规范：

```
<type>(<scope>): <subject>

<body>

<footer>
```

类型：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码风格调整
- `refactor`: 代码重构
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建、依赖等

示例：
```
feat(menu): add custom menu management API

- Add POST /api/v1/wechat/menu endpoint
- Add GET /api/v1/wechat/menu endpoint
- Add DELETE /api/v1/wechat/menu endpoint

Closes #123
```

## 测试指南

### 运行测试

#### Wechat_service 测试

```bash
# 运行所有测试
cd Wechat_service
python -m pytest

# 运行特定测试文件
python -m pytest tests/test_health.py

# 运行特定测试函数
python -m pytest tests/test_health.py::test_health_check

# 显示覆盖率
python -m pytest --cov=app tests/
```

#### usr_system 测试

```bash
# 运行所有测试
cd usr_system
python -m pytest

# 运行特定测试文件
python -m pytest tests/test_health.py

# 显示覆盖率
python -m pytest --cov tests/
```

### 编写测试

#### 单元测试示例

```python
# tests/test_user_service.py
import pytest
from app.services.wechat.token_service import TokenService
from app.core.cache import redis_client

@pytest.fixture
def token_service():
    """创建 TokenService 实例。"""
    return TokenService()

def test_get_token_from_cache(token_service):
    """测试从缓存获取 token。"""
    # 设置缓存
    redis_client.set("wechat_access_token", "test_token", ex=7200)

    # 获取 token
    token = token_service.get_token()

    # 断言
    assert token == "test_token"

def test_get_token_from_api(token_service, mocker):
    """测试从 API 获取 token。"""
    # Mock API 调用
    mock_response = {"access_token": "new_token", "expires_in": 7200}
    mocker.patch("httpx.post", return_value=mock_response)

    # 获取 token
    token = token_service.get_token()

    # 断言
    assert token == "new_token"
```

#### 集成测试示例

```python
# tests/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    """创建测试客户端。"""
    return TestClient(app)

def test_health_check(client):
    """测试健康检查接口。"""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_create_menu(client, auth_headers):
    """测试创建菜单接口。"""
    menu_data = {
        "button": [
            {
                "name": "菜单1",
                "type": "view",
                "url": "https://example.com"
            }
        ]
    }

    response = client.post(
        "/api/v1/wechat/menu",
        json=menu_data,
        headers=auth_headers
    )

    assert response.status_code == 200
```

### 测试覆盖率

目标：核心业务逻辑覆盖率 ≥ 80%

```bash
# 生成覆盖率报告
python -m pytest --cov=app --cov-report=html tests/

# 查看报告
open htmlcov/index.html
```

## 常见任务

### 添加新的 API 端点

#### 1. 创建 Schema（数据验证）

```python
# Wechat_service/app/schemas/example.py
from pydantic import BaseModel

class ExampleRequest(BaseModel):
    """示例请求模型。"""
    name: str
    description: str

class ExampleResponse(BaseModel):
    """示例响应模型。"""
    id: int
    name: str
    description: str
```

#### 2. 创建 Service（业务逻辑）

```python
# Wechat_service/app/services/wechat/example_service.py
from app.models import Example
from app.core.database import SessionLocal

class ExampleService:
    """示例服务。"""

    def create_example(self, name: str, description: str) -> Example:
        """创建示例。"""
        db = SessionLocal()
        example = Example(name=name, description=description)
        db.add(example)
        db.commit()
        db.refresh(example)
        return example
```

#### 3. 创建 API 路由

```python
# Wechat_service/app/api/v1/example.py
from fastapi import APIRouter, Depends
from app.schemas.example import ExampleRequest, ExampleResponse
from app.services.wechat.example_service import ExampleService

router = APIRouter(prefix="/example", tags=["example"])

@router.post("/", response_model=ExampleResponse)
async def create_example(request: ExampleRequest):
    """创建示例。"""
    service = ExampleService()
    example = service.create_example(request.name, request.description)
    return example
```

#### 4. 注册路由

```python
# Wechat_service/app/api/router.py
from fastapi import APIRouter
from app.api.v1 import example

router = APIRouter(prefix="/api/v1")
router.include_router(example.router)
```

### 添加数据库迁移

使用 Alembic 进行数据库迁移：

```bash
# 初始化 Alembic
alembic init alembic

# 创建迁移
alembic revision --autogenerate -m "Add new table"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

### 调试技巧

#### 使用 Python Debugger

```python
import pdb

def my_function():
    x = 10
    pdb.set_trace()  # 在这里暂停
    y = x + 5
    return y
```

#### 使用 FastAPI 调试模式

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI(debug=True)
```

#### 查看 SQL 查询

```python
# 启用 SQLAlchemy 日志
import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

### 性能优化

#### 使用缓存

```python
from app.core.cache import redis_client

# 设置缓存
redis_client.set("key", "value", ex=3600)

# 获取缓存
value = redis_client.get("key")
```

#### 使用数据库索引

```python
from sqlalchemy import Index

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), index=True)

    __table_args__ = (
        Index('idx_username_email', 'username', 'email'),
    )
```

#### 异步处理

```python
from fastapi import BackgroundTasks

@app.post("/send-message")
async def send_message(background_tasks: BackgroundTasks):
    """发送消息（异步）。"""
    background_tasks.add_task(send_email, "user@example.com")
    return {"message": "Message sent in background"}
```

---

**最后更新**: 2026-04-26
