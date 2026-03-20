"""
Celery Worker启动脚本

使用方法:
    python celery_worker.py

或者直接使用celery命令:
    celery -A app.tasks worker --loglevel=info
"""

from app.tasks import celery_app

if __name__ == '__main__':
    celery_app.worker_main([
        'worker',
        '--loglevel=info',
        '--concurrency=4',
        '--max-tasks-per-child=50'
    ])
