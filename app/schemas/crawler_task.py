"""
爬虫任务Pydantic schemas
用于API请求/响应验证
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field, field_validator


class CrawlRuleSchema(BaseModel):
    """爬取规则schema"""
    selector: str = Field(..., min_length=1, description="CSS选择器或XPath")
    extract_fields: List[str] = Field(..., min_items=1, description="要提取的字段列表")
    follow_links: bool = Field(False, description="是否跟踪链接")
    max_depth: int = Field(1, ge=1, le=10, description="最大爬取深度")


class CrawlerTaskBase(BaseModel):
    """爬虫任务基础schema"""
    name: str = Field(..., min_length=1, max_length=200, description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    target_url: str = Field(..., description="目标URL")
    crawl_rules: List[CrawlRuleSchema] = Field(..., min_items=1, description="爬取规则列表")
    schedule: Optional[str] = Field(None, description="Cron表达式")
    
    @field_validator('schedule')
    @classmethod
    def validate_cron(cls, v: Optional[str]) -> Optional[str]:
        """验证cron表达式格式"""
        if v is None:
            return v
        
        # 简单验证：cron表达式应该有5或6个字段
        parts = v.strip().split()
        if len(parts) not in [5, 6]:
            raise ValueError('Cron表达式格式无效，应该有5或6个字段')
        
        return v


class CrawlerTaskCreate(CrawlerTaskBase):
    """创建爬虫任务schema"""
    pass


class CrawlerTaskUpdate(BaseModel):
    """更新爬虫任务schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    target_url: Optional[str] = None
    crawl_rules: Optional[List[CrawlRuleSchema]] = Field(None, min_items=1)
    schedule: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(active|paused|failed)$")
    
    @field_validator('schedule')
    @classmethod
    def validate_cron(cls, v: Optional[str]) -> Optional[str]:
        """验证cron表达式格式"""
        if v is None:
            return v
        
        parts = v.strip().split()
        if len(parts) not in [5, 6]:
            raise ValueError('Cron表达式格式无效')
        
        return v


class CrawlerTaskResponse(CrawlerTaskBase):
    """爬虫任务响应schema"""
    id: UUID
    status: str
    last_run_time: Optional[datetime]
    next_run_time: Optional[datetime]
    total_runs: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True  # Pydantic v2
