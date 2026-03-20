"""
爬取历史数据模型
需求: 10.1, 10.2, 10.3, 10.4
"""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, String, DateTime, JSON, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class CrawlHistory(Base):
    """
    爬取历史模型
    记录每次爬取任务的执行信息和结果
    """
    
    __tablename__ = "crawl_history"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 关联任务
    task_id = Column(UUID(as_uuid=True), ForeignKey('crawler_tasks.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # 执行信息
    start_time = Column(DateTime, nullable=False, default=get_china_now)
    end_time = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default='running')  # running, completed, failed, stopped
    
    # 统计数据
    pages_crawled = Column(Integer, nullable=False, default=0)
    documents_created = Column(Integer, nullable=False, default=0)
    documents_updated = Column(Integer, nullable=False, default=0)
    errors_count = Column(Integer, nullable=False, default=0)
    
    # 详细日志（JSON格式）
    crawled_urls = Column(JSON, nullable=False, default=list)  # 已爬取的URL列表
    error_logs = Column(JSON, nullable=False, default=list)  # 错误日志列表
    skipped_urls = Column(JSON, nullable=False, default=list)  # 跳过的URL列表
    
    # 配置快照（记录执行时的配置）
    config_snapshot = Column(JSON, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    
    def __init__(self, **kwargs):
        """初始化时设置默认值"""
        if 'status' not in kwargs:
            kwargs['status'] = 'running'
        if 'pages_crawled' not in kwargs:
            kwargs['pages_crawled'] = 0
        if 'documents_created' not in kwargs:
            kwargs['documents_created'] = 0
        if 'documents_updated' not in kwargs:
            kwargs['documents_updated'] = 0
        if 'errors_count' not in kwargs:
            kwargs['errors_count'] = 0
        if 'crawled_urls' not in kwargs:
            kwargs['crawled_urls'] = []
        if 'error_logs' not in kwargs:
            kwargs['error_logs'] = []
        if 'skipped_urls' not in kwargs:
            kwargs['skipped_urls'] = []
        if 'start_time' not in kwargs:
            kwargs['start_time'] = get_china_now()
        if 'created_at' not in kwargs:
            kwargs['created_at'] = get_china_now()
        super().__init__(**kwargs)
    
    def __repr__(self) -> str:
        return f"<CrawlHistory(id={self.id}, task_id={self.task_id}, status='{self.status}')>"
    
    def add_crawled_url(self, url: str, title: str = None):
        """添加已爬取的URL"""
        if self.crawled_urls is None:
            self.crawled_urls = []
        self.crawled_urls.append({
            'url': url,
            'title': title,
            'crawled_at': get_china_now().isoformat()
        })
        self.pages_crawled = len(self.crawled_urls)
    
    def add_error(self, url: str, error: str):
        """添加错误日志"""
        if self.error_logs is None:
            self.error_logs = []
        self.error_logs.append({
            'url': url,
            'error': error,
            'time': get_china_now().isoformat()
        })
        self.errors_count = len(self.error_logs)
    
    def add_skipped_url(self, url: str, reason: str):
        """添加跳过的URL"""
        if self.skipped_urls is None:
            self.skipped_urls = []
        self.skipped_urls.append({
            'url': url,
            'reason': reason,
            'time': get_china_now().isoformat()
        })
    
    def complete(self, documents_created: int = 0, documents_updated: int = 0):
        """标记为完成"""
        self.status = 'completed'
        self.end_time = get_china_now()
        self.documents_created = documents_created
        self.documents_updated = documents_updated
    
    def fail(self, error: str = None):
        """标记为失败"""
        self.status = 'failed'
        self.end_time = get_china_now()
        if error:
            self.add_error('', error)
    
    def stop(self):
        """标记为停止"""
        self.status = 'stopped'
        self.end_time = get_china_now()
    
    @property
    def duration_seconds(self) -> Optional[float]:
        """获取执行时长（秒）"""
        if self.end_time and self.start_time:
            return (self.end_time - self.start_time).total_seconds()
        return None
