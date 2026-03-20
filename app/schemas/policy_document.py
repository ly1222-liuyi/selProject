"""
政策文档Pydantic schemas
用于API请求/响应验证
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from uuid import UUID
from pydantic import BaseModel, Field, HttpUrl


class PolicyDocumentBase(BaseModel):
    """政策文档基础schema"""
    title: str = Field(..., min_length=1, max_length=500, description="文档标题")
    content: str = Field(..., min_length=1, description="文档正文内容")
    summary: Optional[str] = Field(None, description="文档摘要")
    source_url: str = Field(..., description="来源URL")
    source_department: Optional[str] = Field(None, max_length=200, description="来源学院/部门")
    source_type: Literal['crawler', 'web_search', 'media_crawler'] = Field('crawler', description="信息源类型: crawler(爬虫采集) 或 web_search(网络搜索)")
    knowledge_base_id: str = Field('default', description="知识库ID")
    publish_date: Optional[datetime] = Field(None, description="发布时间")
    tags: Optional[List[str]] = Field(None, description="标签列表")
    metadata: Optional[Dict[str, Any]] = Field(None, description="额外元数据")
    external_links: Optional[List[str]] = Field(None, description="页面中发现的外部链接列表")


class PolicyDocumentCreate(PolicyDocumentBase):
    """创建政策文档schema"""
    pass


class PolicyDocumentUpdate(BaseModel):
    """更新政策文档schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = Field(None, min_length=1)
    summary: Optional[str] = None
    source_department: Optional[str] = Field(None, max_length=200)
    source_type: Optional[Literal['crawler', 'web_search', 'media_crawler']] = None
    publish_date: Optional[datetime] = None
    status: Optional[str] = Field(None, pattern="^(active|expired|archived)$")
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None
    external_links: Optional[List[str]] = None
    content_hash: Optional[str] = None


class PolicyDocumentResponse(PolicyDocumentBase):
    """政策文档响应schema"""
    id: UUID
    status: str
    source_type: Literal['crawler', 'web_search', 'media_crawler']
    content_hash: str
    crawl_date: datetime
    last_update_date: datetime
    
    class Config:
        from_attributes = True  # Pydantic v2
