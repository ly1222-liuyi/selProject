"""
爬虫全局配置数据模型
需求: 12.1, 12.2, 12.3
"""

from datetime import datetime, timezone, timedelta
from typing import Optional, Dict, Any
from sqlalchemy import Column, String, DateTime, JSON, Integer

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


# 默认配置值
DEFAULT_CRAWLER_CONFIG = {
    'default_crawl_mode': 'recursive',
    'default_max_depth': 3,
    'default_max_pages': 50,
    'default_request_interval': 1000,
    'default_concurrent_requests': 1,
    'default_include_external_links': True,  # 默认包含外部链接
    'default_external_link_depth': 0,  # 外部链接默认只爬取首页
    'default_url_exclude_patterns': [
        '*.jpg', '*.jpeg', '*.png', '*.gif', '*.bmp', '*.ico', '*.svg',
        '*.css', '*.js', '*.woff', '*.woff2', '*.ttf', '*.eot',
        '*.pdf', '*.doc', '*.docx', '*.xls', '*.xlsx', '*.ppt', '*.pptx',
        '*.zip', '*.rar', '*.7z', '*.tar', '*.gz',
        '*/static/*', '*/assets/*'
    ]
}


class CrawlerConfig(Base):
    """
    爬虫全局配置模型
    存储爬虫的全局默认配置
    """
    
    __tablename__ = "crawler_config"
    
    # 主键
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # 配置键值
    key = Column(String(100), nullable=False, unique=True, index=True)
    value = Column(JSON, nullable=False)
    
    # 时间戳
    updated_at = Column(DateTime, nullable=False, default=get_china_now, onupdate=get_china_now)
    
    def __init__(self, **kwargs):
        """初始化时设置默认值"""
        if 'updated_at' not in kwargs:
            kwargs['updated_at'] = get_china_now()
        super().__init__(**kwargs)
    
    def __repr__(self) -> str:
        return f"<CrawlerConfig(key='{self.key}')>"
    
    @classmethod
    def get_default_config(cls) -> Dict[str, Any]:
        """获取默认配置"""
        return DEFAULT_CRAWLER_CONFIG.copy()
