"""
爬虫任务数据模型
需求: 1.1, 5.1, 爬虫管理模块
"""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, String, DateTime, JSON, Text, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class CrawlerTask(Base):
    """
    爬虫任务模型
    存储爬虫任务配置和执行状态
    """
    
    __tablename__ = "crawler_tasks"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 基本信息
    name = Column(String(200), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    
    # 任务类型
    task_type = Column(String(20), nullable=False, default='url')  # url/keyword
    
    # 目标配置
    target_url = Column(String(1000), nullable=True)  # URL检索时使用
    search_keywords = Column(String(500), nullable=True)  # 全网检索时使用的关键词
    crawl_rules = Column(JSON, nullable=False, default=list)  # 存储CrawlRule列表
    
    # 爬取模式配置
    crawl_mode = Column(String(20), nullable=False, default='recursive')  # single/recursive
    max_depth = Column(Integer, nullable=False, default=3)  # 最大爬取深度 (1-10)
    max_pages = Column(Integer, nullable=False, default=50)  # 最大页面数 (1-1000)
    
    # URL过滤规则
    url_include_patterns = Column(JSON, nullable=False, default=list)  # 白名单
    url_exclude_patterns = Column(JSON, nullable=False, default=list)  # 黑名单
    
    # 请求控制
    request_interval = Column(Integer, nullable=False, default=1000)  # 请求间隔(ms)
    concurrent_requests = Column(Integer, nullable=False, default=1)  # 并发数 (1-10)
    
    # 外部链接配置
    include_external_links = Column(Integer, nullable=False, default=1)  # 是否包含外部链接 (0/1)
    external_link_depth = Column(Integer, nullable=False, default=0)  # 外部链接爬取深度 (0=只爬首页)
    
    # 调度配置
    schedule = Column(String(100), nullable=True)  # cron表达式
    schedule_preset = Column(String(20), nullable=True)  # 预设周期: hourly/daily/weekly/monthly
    
    # 执行状态
    status = Column(String(20), nullable=False, default='active', index=True)  # active, paused, failed, running
    last_run_time = Column(DateTime, nullable=True, index=True)
    next_run_time = Column(DateTime, nullable=True)
    
    # 统计信息
    total_runs = Column(JSON, nullable=True, default=dict)  # 运行统计
    
    # 时间戳（使用中国时间）
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    updated_at = Column(DateTime, nullable=False, default=get_china_now, onupdate=get_china_now)
    
    def __init__(self, **kwargs):
        """初始化时设置默认值"""
        # 设置默认值
        if 'status' not in kwargs:
            kwargs['status'] = 'active'
        if 'task_type' not in kwargs:
            kwargs['task_type'] = 'url'
        if 'crawl_mode' not in kwargs:
            kwargs['crawl_mode'] = 'recursive'
        if 'max_depth' not in kwargs:
            kwargs['max_depth'] = 3
        if 'max_pages' not in kwargs:
            kwargs['max_pages'] = 50
        if 'request_interval' not in kwargs:
            kwargs['request_interval'] = 1000
        if 'concurrent_requests' not in kwargs:
            kwargs['concurrent_requests'] = 1
        if 'include_external_links' not in kwargs:
            kwargs['include_external_links'] = 1
        if 'external_link_depth' not in kwargs:
            kwargs['external_link_depth'] = 0
        if 'url_include_patterns' not in kwargs:
            kwargs['url_include_patterns'] = []
        if 'url_exclude_patterns' not in kwargs:
            kwargs['url_exclude_patterns'] = []
        if 'crawl_rules' not in kwargs:
            kwargs['crawl_rules'] = []
        if 'created_at' not in kwargs:
            kwargs['created_at'] = get_china_now()
        if 'updated_at' not in kwargs:
            kwargs['updated_at'] = get_china_now()
        if 'total_runs' not in kwargs:
            kwargs['total_runs'] = {}
        super().__init__(**kwargs)
    
    def __repr__(self) -> str:
        return f"<CrawlerTask(id={self.id}, name='{self.name}', mode='{self.crawl_mode}', status='{self.status}')>"


class CrawlRule:
    """
    爬取规则（非数据库模型，用于JSON序列化）
    定义如何从网页中提取内容
    """
    
    def __init__(
        self,
        selector: str,
        extract_fields: List[str],
        follow_links: bool = False,
        max_depth: int = 1
    ):
        self.selector = selector
        self.extract_fields = extract_fields
        self.follow_links = follow_links
        self.max_depth = max_depth
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "selector": self.selector,
            "extract_fields": self.extract_fields,
            "follow_links": self.follow_links,
            "max_depth": self.max_depth
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CrawlRule':
        """从字典创建"""
        return cls(
            selector=data["selector"],
            extract_fields=data["extract_fields"],
            follow_links=data.get("follow_links", False),
            max_depth=data.get("max_depth", 1)
        )
    
    def __repr__(self) -> str:
        return f"<CrawlRule(selector='{self.selector}', fields={self.extract_fields})>"
