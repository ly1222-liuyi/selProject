"""
Celery任务模块
需求: 5.1, 5.5

使用Celery实现异步任务和定时调度
"""

from celery import Celery
from app.config import settings

# 创建Celery应用实例
celery_app = Celery(
    'campus_knowledge_agent',
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=['app.tasks.crawler_tasks']
)

# Celery配置
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Asia/Shanghai',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1小时超时
    task_soft_time_limit=3000,  # 50分钟软超时
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)

# Celery Beat定时任务配置
celery_app.conf.beat_schedule = {
    # 示例：每天凌晨2点执行爬取任务
    'crawl-all-tasks-daily': {
        'task': 'app.tasks.crawler_tasks.crawl_all_active_tasks',
        'schedule': 3600.0 * 24,  # 24小时
        'options': {'expires': 3600.0}
    },
}

__all__ = ['celery_app']
