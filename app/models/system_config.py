"""
系统配置数据模型
需求: 系统设置模块

存储系统级配置，包括LLM、搜索引擎、向量检索等配置
"""

from datetime import datetime, timezone, timedelta
from sqlalchemy import Column, String, DateTime, JSON, Integer

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class SystemConfig(Base):
    """
    系统配置模型
    存储系统级配置
    """
    
    __tablename__ = "system_config"
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 配置分类（llm, search, vector等）
    category = Column(String(50), nullable=False, index=True)
    
    # 配置键值
    key = Column(String(100), nullable=False, index=True)
    value = Column(JSON, nullable=False)
    
    # 时间戳
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    updated_at = Column(DateTime, nullable=False, default=get_china_now, onupdate=get_china_now)
    
    def __init__(self, **kwargs):
        """初始化时设置默认值"""
        if 'created_at' not in kwargs:
            kwargs['created_at'] = get_china_now()
        if 'updated_at' not in kwargs:
            kwargs['updated_at'] = get_china_now()
        super().__init__(**kwargs)
    
    def __repr__(self) -> str:
        return f"<SystemConfig(category='{self.category}', key='{self.key}')>"
