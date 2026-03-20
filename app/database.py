"""
数据库连接和会话管理
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from typing import Generator

from app.config import settings

# 创建基类
Base = declarative_base()

# 延迟初始化引擎和会话
engine = None
SessionLocal = None


def init_engine():
    """初始化数据库引擎"""
    global engine, SessionLocal
    if engine is None:
        # 为MySQL/PostgreSQL添加字符集参数
        connect_args = {}
        if 'mysql' in settings.database_url.lower():
            connect_args = {"charset": "utf8mb4"}
        elif 'postgresql' in settings.database_url.lower():
            connect_args = {"client_encoding": "utf8"}
        
        engine = create_engine(
            settings.database_url,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            echo=settings.debug,
            connect_args=connect_args
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return engine


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话的依赖注入函数
    用于FastAPI的Depends
    """
    if SessionLocal is None:
        init_engine()
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    初始化数据库
    创建所有表
    """
    if engine is None:
        init_engine()
    Base.metadata.create_all(bind=engine)
