# FastAPI TodoList 后端服务

一个基于 FastAPI 和 MySQL 的企业级 TodoList 后端服务 Demo，遵循最佳实践的项目结构。

## 技术栈

- **Framework**: FastAPI 0.115.5
- **Database**: MySQL 8.0+
- **ORM**: SQLAlchemy 2.0 (异步模式)
- **Data Validation**: Pydantic v2
- **ASGI Server**: Uvicorn

## 功能特性

- ✅ 完整的 Todo CRUD 操作
- ✅ RESTful API 设计
- ✅ 异步数据库操作
- ✅ 依赖注入模式
- ✅ 类型安全（完整类型注解）
- ✅ 数据验证和序列化
- ✅ 分页、搜索和过滤
- ✅ 自动生成 API 文档
- ✅ CORS 支持

## 项目结构

```
fastapi_todolist/
├── app/
│   ├── __init__.py
│   ├── main.py                  # 应用程序入口
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           └── todo.py      # Todo 路由端点
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py            # 配置管理
│   │   └── database.py          # 数据库连接
│   ├── crud/
│   │   ├── __init__.py
│   │   └── crud_todo.py         # CRUD 操作
│   ├── models/
│   │   ├── __init__.py
│   │   └── todo.py              # 数据库模型
│   └── schemas/
│       ├── __init__.py
│       └── todo.py              # Pydantic 模型
├── .env                         # 环境变量配置（需自行创建）
├── .env.example                 # 环境变量配置示例
├── requirements.txt             # 项目依赖
└── README.md
```

## 快速开始

### 1. 环境要求

- Python 3.10+
- MySQL 8.0+
- pip

### 2. 安装依赖

```bash
# 克隆或下载项目后，进入项目目录
cd fastapi_todolist

# 安装 Python 依赖
pip install -r requirements.txt
```

### 3. 配置数据库

首先在 MySQL 中创建数据库：

```sql
CREATE DATABASE todolist CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

复制 `.env.example` 文件并重命名为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置数据库连接信息：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=todolist
```

### 4. 启动服务

```bash
# 开发模式（自动重载）
python app/main.py

# 或使用 uvicorn 命令
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. 访问 API 文档

启动后，访问以下地址查看自动生成的 API 文档：

- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc
- OpenAPI JSON: http://localhost:8000/api/openapi.json

## API 端点

### Todo 操作

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | `/api/v1/todos/` | 创建新任务 |
| GET | `/api/v1/todos/` | 获取任务列表 |
| GET | `/api/v1/todos/{todo_id}` | 获取单个任务 |
| PUT | `/api/v1/todos/{todo_id}` | 更新任务 |
| DELETE | `/api/v1/todos/{todo_id}` | 删除任务 |

### 查询参数

获取任务列表支持以下查询参数：

- `skip`: 跳过记录数（分页）
- `limit`: 返回记录数（分页，最大 100）
- `completed`: 过滤完成状态（true/false）
- `priority`: 过滤优先级（1-5）
- `search`: 搜索关键词（搜索标题和描述）

### 使用示例

#### 创建任务

```bash
curl -X POST "http://localhost:8000/api/v1/todos/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "完成项目文档",
    "description": "编写完整的 API 文档",
    "priority": 5,
    "completed": false
  }'
```

#### 获取任务列表

```bash
# 获取所有任务
curl "http://localhost:8000/api/v1/todos/"

# 获取未完成的高优先级任务
curl "http://localhost:8000/api/v1/todos/?completed=false&priority=5"

# 搜索任务
curl "http://localhost:8000/api/v1/todos/?search=项目"
```

#### 更新任务

```bash
curl -X PUT "http://localhost:8000/api/v1/todos/1" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": true
  }'
```

#### 删除任务

```bash
curl -X DELETE "http://localhost:8000/api/v1/todos/1"
```

## 数据模型

### Todo 模型

```json
{
  "id": 1,
  "title": "任务标题",
  "description": "任务描述",
  "completed": false,
  "priority": 3,
  "created_at": "2026-01-30T10:00:00",
  "updated_at": "2026-01-30T10:00:00"
}
```

### 字段说明

- `id`: 任务唯一标识（自动生成）
- `title`: 任务标题（必填，最大 200 字符）
- `description`: 任务描述（可选）
- `completed`: 完成状态（默认 false）
- `priority`: 优先级（1-5，5 最高，默认 1）
- `created_at`: 创建时间（自动生成）
- `updated_at`: 更新时间（自动更新）

## 核心设计

### 1. 异步数据库操作

使用 SQLAlchemy 2.0 的异步 API 和 aiomysql 驱动：

```python
async def get_todo(db: AsyncSession, todo_id: int):
    result = await db.execute(select(Todo).where(Todo.id == todo_id))
    return result.scalar_one_or_none()
```

### 2. 依赖注入

使用 FastAPI 的依赖注入系统管理数据库会话：

```python
@router.get("/todos/")
async def get_todos(db: AsyncSession = Depends(get_db)):
    # 使用 db 会话
    pass
```

### 3. 分层架构

- **API Layer** (`app/api`): 处理 HTTP 请求和响应
- **CRUD Layer** (`app/crud`): 封装数据库操作逻辑
- **Model Layer** (`app/models`): 定义数据库表结构
- **Schema Layer** (`app/schemas`): 定义请求/响应数据结构

### 4. 配置管理

使用 Pydantic Settings 从环境变量加载配置：

```python
from app.core.config import settings

database_url = settings.database_url
```

## 生产环境部署建议

1. **使用生产级 ASGI 服务器**：
   ```bash
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **配置 CORS**：根据实际需求限制允许的域名

3. **数据库连接池**：根据负载调整连接池大小

4. **环境变量**：使用安全的方式管理敏感配置

5. **日志记录**：添加完整的日志系统

6. **监控告警**：集成 APM 工具

## 扩展建议

- [ ] 添加用户认证和授权（JWT）
- [ ] 添加单元测试和集成测试
- [ ] 添加日志系统（structlog）
- [ ] 添加缓存层（Redis）
- [ ] 添加任务队列（Celery）
- [ ] 添加 Docker 支持
- [ ] 添加 CI/CD 配置

## 许可证

MIT License
