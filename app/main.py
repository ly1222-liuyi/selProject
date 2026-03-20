"""
FastAPI应用主入口
"""

import sys
import asyncio

# Windows兼容性修复：设置事件循环策略
# Crawl4AI在Windows上需要SelectorEventLoop而不是默认的ProactorEventLoop
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import init_db
from app.qdrant_client import init_qdrant_collection
from app.redis_client import close_redis_client
from app.qdrant_client import close_qdrant_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时初始化资源，关闭时清理资源
    """
    # 启动时初始化
    print("正在初始化应用...")
    
    # 初始化数据库
    init_db()
    print("数据库初始化完成")
    
    # 初始化Qdrant集合
    try:
        init_qdrant_collection()
        print("Qdrant向量数据库初始化完成")
    except Exception as e:
        print(f"Qdrant初始化失败: {e}")
    
    yield
    
    # 关闭时清理资源
    print("正在关闭应用...")
    close_redis_client()
    close_qdrant_client()
    print("资源清理完成")


# 创建FastAPI应用实例
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="校园知识问答Agent系统 - 智能政策咨询服务",
    lifespan=lifespan
)

# Debug: Print registered routes
@app.on_event("startup")
async def startup_event():
    print("\nRegistered Routes:")
    for route in app.routes:
        if hasattr(route, "path"):
             print(f"- {route.path} [{','.join(route.methods)}]")
    print("\n")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """根路径 - 健康检查"""
    return {
        "message": "Campus Knowledge Agent API",
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    from app.redis_client import test_redis_connection
    from app.qdrant_client import test_qdrant_connection
    
    # 测试各个服务的连接状态
    redis_status = "connected" if test_redis_connection() else "disconnected"
    
    try:
        qdrant_status = "connected" if test_qdrant_connection() else "disconnected"
    except Exception as e:
        qdrant_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "redis": redis_status,
        "qdrant": qdrant_status
    }


# 导入并注册路由
from app.api.retrieval import router as retrieval_router
from app.api.query_agent import router as query_agent_router
from app.api.crawler import router as crawler_router
from app.api.monitoring import router as monitoring_router
from app.api.crawler_management import router as crawler_management_router
from app.api.system_settings import router as system_settings_router
from app.api.knowledge_base import router as knowledge_base_router
from app.api.document import router as document_router
from app.api.security import router as security_router
from app.api.media_crawler import router as media_crawler_router

app.include_router(retrieval_router)
app.include_router(query_agent_router)
app.include_router(crawler_router)
app.include_router(monitoring_router)
app.include_router(crawler_management_router)
app.include_router(system_settings_router)
app.include_router(knowledge_base_router)
app.include_router(document_router)
app.include_router(security_router)
app.include_router(media_crawler_router)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
