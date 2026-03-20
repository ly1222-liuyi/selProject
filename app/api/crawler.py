"""
爬虫管理API
需求: 5.5

提供手动触发爬取任务的API接口
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from app.database import get_db
from app.models.crawler_task import CrawlerTask
from app.tasks.crawler_tasks import execute_crawl_task, crawl_all_active_tasks


router = APIRouter(prefix="/api/crawler", tags=["crawler"])


class TriggerCrawlRequest(BaseModel):
    """触发爬取请求"""
    max_pages: int = 0  # 0表示无限制


class TriggerCrawlResponse(BaseModel):
    """触发爬取响应"""
    success: bool
    message: str
    task_id: str
    celery_task_id: str


class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str
    task_name: str
    status: str
    target_url: Optional[str] = None
    last_run_time: Optional[str] = None


@router.post("/tasks/{task_id}/trigger", response_model=TriggerCrawlResponse)
async def trigger_crawl_task(
    task_id: str,
    request: TriggerCrawlRequest,
    db: Session = Depends(get_db)
) -> TriggerCrawlResponse:
    """
    手动触发单个爬取任务
    
    需求: 5.5
    
    Args:
        task_id: 爬虫任务ID
        request: 触发请求参数
        db: 数据库会话
        
    Returns:
        TriggerCrawlResponse: 触发结果
    """
    # 检查任务是否存在
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"爬虫任务不存在: {task_id}"
        )
    
    # 异步执行爬取任务
    celery_result = execute_crawl_task.delay(task_id, max_pages=request.max_pages)
    
    return TriggerCrawlResponse(
        success=True,
        message="爬取任务已提交到队列",
        task_id=task_id,
        celery_task_id=celery_result.id
    )


@router.post("/tasks/trigger-all")
async def trigger_all_active_tasks(
    request: TriggerCrawlRequest,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    手动触发所有活跃的爬取任务
    
    需求: 5.5
    
    Args:
        request: 触发请求参数
        db: 数据库会话
        
    Returns:
        Dict: 触发结果
    """
    # 查询活跃任务数量
    active_count = db.query(CrawlerTask).filter(
        CrawlerTask.status == 'active'
    ).count()
    
    if active_count == 0:
        return {
            'success': False,
            'message': '没有活跃的爬取任务',
            'active_tasks': 0
        }
    
    # 异步执行所有任务
    celery_result = crawl_all_active_tasks.delay(max_pages=request.max_pages)
    
    return {
        'success': True,
        'message': f'已提交 {active_count} 个爬取任务到队列',
        'active_tasks': active_count,
        'celery_task_id': celery_result.id
    }


@router.get("/tasks/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(
    task_id: str,
    db: Session = Depends(get_db)
) -> TaskStatusResponse:
    """
    获取爬取任务状态
    
    Args:
        task_id: 爬虫任务ID
        db: 数据库会话
        
    Returns:
        TaskStatusResponse: 任务状态
    """
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"爬虫任务不存在: {task_id}"
        )
    
    return TaskStatusResponse(
        task_id=task.id,
        task_name=task.name,
        status=task.status,
        target_url=task.target_url,
        last_run_time=task.last_run_time.isoformat() if task.last_run_time else None
    )


@router.get("/tasks", response_model=List[TaskStatusResponse])
async def list_crawler_tasks(
    status: str = None,
    db: Session = Depends(get_db)
) -> List[TaskStatusResponse]:
    """
    列出所有爬取任务
    
    Args:
        status: 可选的状态过滤（active, paused, failed, running）
        db: 数据库会话
        
    Returns:
        List[TaskStatusResponse]: 任务列表
    """
    query = db.query(CrawlerTask)
    
    if status:
        query = query.filter(CrawlerTask.status == status)
    
    tasks = query.all()
    
    return [
        TaskStatusResponse(
            task_id=str(task.id),
            task_name=task.name,
            status=task.status,
            target_url=task.target_url,
            last_run_time=task.last_run_time.isoformat() if task.last_run_time else None
        )
        for task in tasks
    ]
