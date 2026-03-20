"""
爬虫管理API
需求: 爬虫管理模块

提供爬虫任务的CRUD、状态管理、配置和历史记录API
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from uuid import UUID, uuid4

from app.database import get_db
import app.database as db_module
from app.models.crawler_task import CrawlerTask, get_china_now
from app.models.crawl_history import CrawlHistory
from app.models.crawler_config import CrawlerConfig, DEFAULT_CRAWLER_CONFIG
from app.schemas.crawler_management import (
    CreateTaskRequest, UpdateTaskRequest, UpdateStatusRequest,
    TaskResponse, TaskListResponse,
    GlobalConfigRequest, GlobalConfigResponse,
    HistoryQuery, HistoryResponse, HistoryDetailResponse, HistoryListResponse,
    SuccessResponse
)
from app.services.scheduler import SchedulerService
from app.services.url_filter import URLFilterService


router = APIRouter(prefix="/api/crawler-management", tags=["crawler-management"])


# ==================== 任务CRUD ====================

@router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    request: CreateTaskRequest,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    创建爬虫任务
    
    需求: 6.1, 6.2
    支持三种任务类型:
    - url: URL检索，爬取指定URL的内容
    - keyword: 全网检索，通过搜索引擎检索关键词
    - security: 安全信息检索，扫描站点安全漏洞
    """
    # 根据任务类型验证必填字段
    if request.task_type == 'url':
        if not request.target_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="URL检索任务必须提供目标URL"
            )
        if not URLFilterService.is_valid_url(request.target_url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的URL格式"
            )
    elif request.task_type == 'keyword':
        if not request.search_keywords or not request.search_keywords.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="全网检索任务必须提供搜索关键词"
            )
    elif request.task_type == 'security':
        if not request.target_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="安全信息检索任务必须提供目标URL"
            )
        if not URLFilterService.is_valid_url(request.target_url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的URL格式"
            )
    
    # 检查任务名称是否重复
    existing = db.query(CrawlerTask).filter(CrawlerTask.name == request.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"任务名称已存在: {request.name}"
        )
    
    # 获取cron表达式
    cron = SchedulerService.get_cron_expression(
        preset=request.schedule_preset,
        custom=request.schedule
    )
    
    # 验证cron表达式
    if cron and not SchedulerService.validate_cron(cron):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的cron表达式"
        )
    
    # 计算下次执行时间
    next_run = SchedulerService.calculate_next_run(cron) if cron else None
    
    # 创建任务
    task = CrawlerTask(
        id=uuid4(),
        name=request.name,
        description=request.description,
        task_type=request.task_type,
        target_url=request.target_url,
        search_keywords=request.search_keywords,
        crawl_mode=request.crawl_mode,
        max_depth=request.max_depth,
        max_pages=request.max_pages,
        url_include_patterns=request.url_include_patterns,
        url_exclude_patterns=request.url_exclude_patterns,
        request_interval=request.request_interval,
        concurrent_requests=request.concurrent_requests,
        schedule=cron,
        schedule_preset=request.schedule_preset,
        next_run_time=next_run,
        crawl_rules=[]
    )
    
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return _task_to_response(task)


@router.get("/tasks", response_model=TaskListResponse)
async def list_tasks(
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
) -> TaskListResponse:
    """
    获取任务列表
    """
    query = db.query(CrawlerTask)
    
    if status_filter:
        query = query.filter(CrawlerTask.status == status_filter)
    
    total = query.count()
    tasks = query.order_by(desc(CrawlerTask.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    return TaskListResponse(
        tasks=[_task_to_response(t) for t in tasks],
        total=total
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    获取任务详情
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    return _task_to_response(task)


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    request: UpdateTaskRequest,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    更新任务
    
    需求: 7.1, 7.2
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    # 检查任务是否正在运行
    if task.status == 'running':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="任务正在运行中，无法编辑"
        )
    
    # 更新字段
    update_data = request.model_dump(exclude_unset=True)
    
    # 处理调度配置
    if 'schedule' in update_data or 'schedule_preset' in update_data:
        cron = SchedulerService.get_cron_expression(
            preset=update_data.get('schedule_preset', task.schedule_preset),
            custom=update_data.get('schedule', task.schedule)
        )
        if cron and not SchedulerService.validate_cron(cron):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的cron表达式"
            )
        task.schedule = cron
        task.next_run_time = SchedulerService.calculate_next_run(cron) if cron else None
    
    # 更新其他字段
    for key, value in update_data.items():
        if key not in ['schedule', 'schedule_preset'] and hasattr(task, key):
            setattr(task, key, value)
    
    if 'schedule_preset' in update_data:
        task.schedule_preset = update_data['schedule_preset']
    
    task.updated_at = get_china_now()
    db.commit()
    db.refresh(task)
    
    return _task_to_response(task)


@router.delete("/tasks/{task_id}", response_model=SuccessResponse)
async def delete_task(
    task_id: str,
    db: Session = Depends(get_db)
) -> SuccessResponse:
    """
    删除任务
    
    需求: 8.3
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    # 检查任务是否正在运行
    if task.status == 'running':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="任务正在运行中，无法删除"
        )
    
    db.delete(task)
    db.commit()
    
    return SuccessResponse(message=f"任务已删除: {task.name}")


# ==================== 任务状态管理 ====================

@router.patch("/tasks/{task_id}/status", response_model=TaskResponse)
async def update_task_status(
    task_id: str,
    request: UpdateStatusRequest,
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    更新任务状态
    
    需求: 8.1, 8.2
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    # 检查任务是否正在运行
    if task.status == 'running' and request.status != 'paused':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="任务正在运行中"
        )
    
    task.status = request.status
    task.updated_at = get_china_now()
    
    # 如果恢复为active，重新计算下次执行时间
    if request.status == 'active' and task.schedule:
        task.next_run_time = SchedulerService.calculate_next_run(task.schedule)
    
    db.commit()
    db.refresh(task)
    
    return _task_to_response(task)


@router.post("/tasks/{task_id}/trigger", response_model=SuccessResponse)
async def trigger_task(
    task_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
) -> SuccessResponse:
    """
    手动触发任务执行
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    # 修改：允许在failed状态下重新触发，只阻止running状态
    if task.status == 'running':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="任务已在运行中"
        )
    
    # 手动触发时，将状态置为active，确保后台任务能通过状态检查
    task.status = 'active'
    task.updated_at = get_china_now()
    db.commit()

    # 使用BackgroundTasks在后台执行爬取逻辑
    # 注意：这里我们需要创建一个新的DB会话给后台任务使用，因为当前请求的db会话会在请求结束后关闭
    background_tasks.add_task(background_crawl_wrapper, task_id)
    
    return SuccessResponse(message=f"任务已触发: {task.name}")


def background_crawl_wrapper(task_id: str):
    """后台任务包装器，用于管理DB会话"""
    
    # 确保数据库引擎已初始化
    if db_module.SessionLocal is None:
        db_module.init_engine()
        
    db = db_module.SessionLocal()
    try:
        from app.tasks.crawler_tasks import run_crawl_logic
        run_crawl_logic(task_id, db)
    except Exception as e:
        print(f"后台任务执行失败: {e}")
    finally:
        db.close()


@router.post("/tasks/{task_id}/stop", response_model=SuccessResponse)
async def stop_task(
    task_id: str,
    db: Session = Depends(get_db)
) -> SuccessResponse:
    """
    停止正在执行的任务
    
    需求: 9.4
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"任务不存在: {task_id}"
        )
    
    if task.status != 'running':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="任务未在运行中"
        )
    
    # TODO: 实际停止爬取任务
    task.status = 'active'
    task.updated_at = get_china_now()
    db.commit()
    
    return SuccessResponse(message=f"任务已停止: {task.name}")


# ==================== 全局配置 ====================

@router.get("/config", response_model=GlobalConfigResponse)
async def get_config(
    db: Session = Depends(get_db)
) -> GlobalConfigResponse:
    """
    获取全局配置
    
    需求: 12.1
    """
    config = _get_global_config(db)
    return GlobalConfigResponse(**config)


@router.put("/config", response_model=GlobalConfigResponse)
async def update_config(
    request: GlobalConfigRequest,
    db: Session = Depends(get_db)
) -> GlobalConfigResponse:
    """
    更新全局配置
    
    需求: 12.2, 12.3
    """
    config_data = request.model_dump()
    
    for key, value in config_data.items():
        config_item = db.query(CrawlerConfig).filter(CrawlerConfig.key == key).first()
        if config_item:
            config_item.value = value
            config_item.updated_at = get_china_now()
        else:
            config_item = CrawlerConfig(key=key, value=value)
            db.add(config_item)
    
    db.commit()
    
    return GlobalConfigResponse(**config_data)


# ==================== 历史记录 ====================

@router.get("/history", response_model=HistoryListResponse)
async def list_history(
    task_id: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
) -> HistoryListResponse:
    """
    获取历史记录列表
    
    需求: 10.1, 10.3
    """
    query = db.query(CrawlHistory)
    
    if task_id:
        query = query.filter(CrawlHistory.task_id == task_id)
    if status_filter:
        query = query.filter(CrawlHistory.status == status_filter)
    
    total = query.count()
    items = query.order_by(desc(CrawlHistory.start_time)).offset((page - 1) * page_size).limit(page_size).all()
    
    # 获取任务名称
    task_names = {}
    task_ids = list(set(h.task_id for h in items))
    if task_ids:
        tasks = db.query(CrawlerTask).filter(CrawlerTask.id.in_(task_ids)).all()
        task_names = {str(t.id): t.name for t in tasks}
    
    return HistoryListResponse(
        items=[_history_to_response(h, task_names.get(str(h.task_id))) for h in items],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/history/{history_id}", response_model=HistoryDetailResponse)
async def get_history_detail(
    history_id: str,
    db: Session = Depends(get_db)
) -> HistoryDetailResponse:
    """
    获取历史记录详情
    
    需求: 10.2, 10.4
    """
    history = db.query(CrawlHistory).filter(CrawlHistory.id == history_id).first()
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"历史记录不存在: {history_id}"
        )
    
    # 获取任务名称
    task = db.query(CrawlerTask).filter(CrawlerTask.id == history.task_id).first()
    task_name = task.name if task else None
    
    return _history_detail_to_response(history, task_name)


# ==================== 辅助函数 ====================

def _task_to_response(task: CrawlerTask) -> TaskResponse:
    """转换任务为响应"""
    # 处理 include_external_links 字段（数据库中是整数0/1，需要转换为布尔值）
    include_external = getattr(task, 'include_external_links', 1)
    if isinstance(include_external, int):
        include_external = bool(include_external)
    elif include_external is None:
        include_external = True
    
    return TaskResponse(
        id=str(task.id),
        name=task.name,
        description=task.description,
        task_type=getattr(task, 'task_type', 'url') or 'url',
        target_url=task.target_url,
        search_keywords=getattr(task, 'search_keywords', None),
        crawl_mode=task.crawl_mode or 'recursive',
        max_depth=task.max_depth or 3,
        max_pages=task.max_pages or 50,
        url_include_patterns=task.url_include_patterns or [],
        url_exclude_patterns=task.url_exclude_patterns or [],
        request_interval=task.request_interval or 1000,
        concurrent_requests=task.concurrent_requests or 1,
        include_external_links=include_external,
        external_link_depth=getattr(task, 'external_link_depth', 0) or 0,
        schedule=task.schedule,
        schedule_preset=task.schedule_preset,
        status=task.status,
        last_run_time=task.last_run_time,
        next_run_time=task.next_run_time,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


def _history_to_response(history: CrawlHistory, task_name: Optional[str] = None) -> HistoryResponse:
    """转换历史记录为响应"""
    return HistoryResponse(
        id=str(history.id),
        task_id=str(history.task_id),
        task_name=task_name,
        start_time=history.start_time,
        end_time=history.end_time,
        status=history.status,
        pages_crawled=history.pages_crawled,
        documents_created=history.documents_created,
        documents_updated=history.documents_updated,
        errors_count=history.errors_count,
        duration_seconds=history.duration_seconds
    )


def _history_detail_to_response(history: CrawlHistory, task_name: Optional[str] = None) -> HistoryDetailResponse:
    """转换历史记录详情为响应"""
    return HistoryDetailResponse(
        id=str(history.id),
        task_id=str(history.task_id),
        task_name=task_name,
        start_time=history.start_time,
        end_time=history.end_time,
        status=history.status,
        pages_crawled=history.pages_crawled,
        documents_created=history.documents_created,
        documents_updated=history.documents_updated,
        errors_count=history.errors_count,
        duration_seconds=history.duration_seconds,
        crawled_urls=history.crawled_urls or [],
        error_logs=history.error_logs or [],
        skipped_urls=history.skipped_urls or [],
        config_snapshot=history.config_snapshot
    )


def _get_global_config(db: Session) -> dict:
    """获取全局配置"""
    config = DEFAULT_CRAWLER_CONFIG.copy()
    
    items = db.query(CrawlerConfig).all()
    for item in items:
        if item.key in config:
            config[item.key] = item.value
    
    return config
