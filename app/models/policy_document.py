"""
政策文档数据模型
需求: 1.3, 1.4, 8.1
"""

import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.types import TypeDecorator

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class JSONEncodedList(TypeDecorator):
    """
    自定义类型:在SQLite中使用JSON存储列表,在PostgreSQL中使用ARRAY
    """
    impl = JSON
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            from sqlalchemy.dialects.postgresql import ARRAY
            return dialect.type_descriptor(ARRAY(String))
        else:
            return dialect.type_descriptor(JSON())

    def process_bind_param(self, value, dialect):
        if dialect.name == 'postgresql':
            return value
        else:
            return value

    def process_result_value(self, value, dialect):
        return value


class PolicyDocument(Base):
    """
    政策文档模型
    存储从各学院网站爬取的政策信息
    """

    __tablename__ = "policy_documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False, index=True)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    source_url = Column(String(1000), nullable=False, unique=True, index=True)
    source_department = Column(String(200), nullable=True, index=True)
    source_type = Column(String(20), nullable=False, default='crawler', index=True)
    knowledge_base_id = Column(String(50), nullable=False, default='default', index=True)
    publish_date = Column(DateTime, nullable=True, index=True)
    crawl_date = Column(DateTime, nullable=False, default=get_china_now)
    last_update_date = Column(DateTime, nullable=False, default=get_china_now, onupdate=get_china_now)
    status = Column(String(20), nullable=False, default='active', index=True)
    tags = Column(JSONEncodedList, nullable=True)
    extra_metadata = Column(JSON, nullable=True)
    content_hash = Column(String(64), nullable=False, index=True)
    
    def __init__(self, **kwargs):
        if 'status' not in kwargs:
            kwargs['status'] = 'active'
        if 'source_type' not in kwargs:
            kwargs['source_type'] = 'crawler'
        if 'crawl_date' not in kwargs:
            kwargs['crawl_date'] = get_china_now()
        if 'last_update_date' not in kwargs:
            kwargs['last_update_date'] = get_china_now()
        if 'content' in kwargs and 'content_hash' not in kwargs:
            kwargs['content_hash'] = self.generate_content_hash(kwargs['content'])
        super().__init__(**kwargs)

    def __repr__(self) -> str:
        return f"<PolicyDocument(id={self.id}, title='{self.title[:50]}...')>"
    
    @staticmethod
    def generate_content_hash(content: str) -> str:
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    
    def update_content_hash(self) -> None:
        if self.content:
            self.content_hash = self.generate_content_hash(self.content)
