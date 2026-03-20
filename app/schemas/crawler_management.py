"""
爬虫管理API Schema
需求: 爬虫管理模块
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator
from uuid import UUID


# ==================== 任务管理 ====================

class CreateTaskRequest(BaseModel):
    """创建爬虫任务请求"""
    name: str = Field(..., min_length=1, max_length=200, description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    
    # 任务类型
    task_type: str = Field(default="url", description="任务类型: url/keyword")
    target_url: Optional[str] = Field(None, description="目标URL（URL检索时必填）")
    search_keywords: Optional[str] = Field(None, description="搜索关键词（全网检索时必填）")
    
    # 爬取配置
    crawl_mode: str = Field(default="recursive", description="爬取模式: single/recursive")
    max_depth: int = Field(default=3, ge=1, le=10, description="最大爬取深度")
    max_pages: int = Field(default=50, ge=1, le=1000, description="最大页面数")
    
    # URL过滤
    url_include_patterns: List[str] = Field(default_factory=list, description="URL白名单")
    url_exclude_patterns: List[str] = Field(default_factory=list, description="URL黑名单")
    
    # 请求控制
    request_interval: int = Field(default=1000, ge=100, le=10000, description="请求间隔(ms)")
    concurrent_requests: int = Field(default=1, ge=1, le=10, description="并发数")
    
    # 外部链接配置
    include_external_links: bool = Field(default=True, description="是否包含外部链接")
    external_link_depth: int = Field(default=0, ge=0, le=5, description="外部链接爬取深度(0=只爬首页)")
    
    # 调度配置
    schedule: Optional[str] = Field(None, description="cron表达式")
    schedule_preset: Optional[str] = Field(None, description="预设周期: hourly/daily/weekly/monthly")
    
    # 创建后立即执行
    run_immediately: bool = Field(default=False, description="创建后立即执行")
    
    @field_validator('task_type')
    @classmethod
    def validate_task_type(cls, v):
        if v not in ['url', 'keyword', 'security']:
            raise ValueError('task_type must be url, keyword or security')
        return v
    
    @field_validator('crawl_mode')
    @classmethod
    def validate_crawl_mode(cls, v):
        if v not in ['single', 'recursive']:
            raise ValueError('crawl_mode must be single or recursive')
        return v
    
    @field_validator('schedule_preset')
    @classmethod
    def validate_schedule_preset(cls, v):
        if v is not None and v not in ['hourly', 'daily', 'weekly', 'monthly', 'none', '']:
            raise ValueError('schedule_preset must be hourly, daily, weekly, monthly or none')
        return v if v and v != 'none' else None


class UpdateTaskRequest(BaseModel):
    """更新爬虫任务请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    task_type: Optional[str] = None
    target_url: Optional[str] = None
    search_keywords: Optional[str] = None
    crawl_mode: Optional[str] = None
    max_depth: Optional[int] = Field(None, ge=1, le=10)
    max_pages: Optional[int] = Field(None, ge=1, le=1000)
    url_include_patterns: Optional[List[str]] = None
    url_exclude_patterns: Optional[List[str]] = None
    request_interval: Optional[int] = Field(None, ge=100, le=10000)
    concurrent_requests: Optional[int] = Field(None, ge=1, le=10)
    include_external_links: Optional[bool] = None
    external_link_depth: Optional[int] = Field(None, ge=0, le=5)
    schedule: Optional[str] = None
    schedule_preset: Optional[str] = None
    
    @field_validator('task_type')
    @classmethod
    def validate_task_type(cls, v):
        if v is not None and v not in ['url', 'keyword', 'security']:
            raise ValueError('task_type must be url, keyword or security')
        return v
    
    @field_validator('crawl_mode')
    @classmethod
    def validate_crawl_mode(cls, v):
        if v is not None and v not in ['single', 'recursive']:
            raise ValueError('crawl_mode must be single or recursive')
        return v
    
    @field_validator('schedule_preset')
    @classmethod
    def validate_schedule_preset(cls, v):
        if v is not None and v not in ['hourly', 'daily', 'weekly', 'monthly', 'none', '']:
            raise ValueError('schedule_preset must be hourly, daily, weekly, monthly or none')
        return v if v and v != 'none' else None


class UpdateStatusRequest(BaseModel):
    """更新任务状态请求"""
    status: str = Field(..., description="状态: active/paused")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        if v not in ['active', 'paused']:
            raise ValueError('status must be active or paused')
        return v


class TaskResponse(BaseModel):
    """任务响应"""
    id: str
    name: str
    description: Optional[str]
    task_type: str
    target_url: Optional[str]
    search_keywords: Optional[str]
    crawl_mode: str
    max_depth: int
    max_pages: int
    url_include_patterns: List[str]
    url_exclude_patterns: List[str]
    request_interval: int
    concurrent_requests: int
    include_external_links: bool
    external_link_depth: int
    schedule: Optional[str]
    schedule_preset: Optional[str]
    status: str
    last_run_time: Optional[datetime]
    next_run_time: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """任务列表响应"""
    tasks: List[TaskResponse]
    total: int


# ==================== 全局配置 ====================

class GlobalConfigRequest(BaseModel):
    """全局配置请求"""
    default_crawl_mode: str = Field(default="recursive")
    default_max_depth: int = Field(default=3, ge=1, le=10)
    default_max_pages: int = Field(default=50, ge=1, le=1000)
    default_request_interval: int = Field(default=1000, ge=100, le=10000)
    default_concurrent_requests: int = Field(default=1, ge=1, le=10)
    default_include_external_links: bool = Field(default=True)
    default_external_link_depth: int = Field(default=0, ge=0, le=5)
    default_url_exclude_patterns: List[str] = Field(default_factory=list)


class GlobalConfigResponse(BaseModel):
    """全局配置响应"""
    default_crawl_mode: str
    default_max_depth: int
    default_max_pages: int
    default_request_interval: int
    default_concurrent_requests: int
    default_include_external_links: bool
    default_external_link_depth: int
    default_url_exclude_patterns: List[str]


# ==================== 历史记录 ====================

class HistoryQuery(BaseModel):
    """历史记录查询"""
    task_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class HistoryResponse(BaseModel):
    """历史记录响应"""
    id: str
    task_id: str
    task_name: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime]
    status: str
    pages_crawled: int
    documents_created: int
    documents_updated: int
    errors_count: int
    duration_seconds: Optional[float] = None
    
    class Config:
        from_attributes = True


class HistoryDetailResponse(HistoryResponse):
    """历史记录详情响应"""
    crawled_urls: List[Dict[str, Any]]
    error_logs: List[Dict[str, Any]]
    skipped_urls: List[Dict[str, Any]]
    config_snapshot: Optional[Dict[str, Any]]


class HistoryListResponse(BaseModel):
    """历史记录列表响应"""
    items: List[HistoryResponse]
    total: int
    page: int
    page_size: int


# ==================== 通用响应 ====================

class SuccessResponse(BaseModel):
    """成功响应"""
    success: bool = True
    message: str


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: str
    detail: Optional[str] = None
