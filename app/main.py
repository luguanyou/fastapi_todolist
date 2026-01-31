"""
FastAPI TodoList 应用程序入口
"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db, close_db
from app.api.v1.endpoints import todo


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    应用程序生命周期管理
    启动时初始化数据库，关闭时清理资源
    """
    # 启动时执行
    print("🚀 正在初始化数据库...")
    await init_db()
    print("✅ 数据库初始化完成")
    
    yield
    
    # 关闭时执行
    print("🔒 正在关闭数据库连接...")
    await close_db()
    print("✅ 数据库连接已关闭")


# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="企业级 FastAPI TodoList 后端服务",
    debug=settings.DEBUG,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# 配置 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(
    todo.router,
    prefix="/api/v1/todos",
    tags=["Todos"]
)


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    """
    根路径端点
    
    Returns:
        dict: 欢迎信息
    """
    return {
        "message": "Welcome to FastAPI TodoList API",
        "docs": "/api/docs",
        "version": settings.APP_VERSION
    }


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """
    健康检查端点
    
    Returns:
        dict: 服务状态
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
