"""
Celery Beat启动脚本（定时任务调度器）

使用方法:
    python celery_beat.py

或者直接使用celery命令:
    celery -A app.tasks beat --loglevel=info
"""

from app.tasks import celery_app

if __name__ == '__main__':
    celery_app.start([
        'beat',
        '--loglevel=info'
    ])
