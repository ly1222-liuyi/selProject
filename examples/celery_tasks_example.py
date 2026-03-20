"""
Celery定时任务使用示例
需求: 5.1, 5.5

演示如何使用Celery执行定时爬取任务
"""

import asyncio
from datetime import datetime

from app.database import SessionLocal
from app.models.crawler_task import CrawlerTask
from app.tasks.crawler_tasks import (
    execute_crawl_task,
    crawl_all_active_tasks,
    schedule_task_by_cron
)


def create_sample_task():
    """创建示例爬取任务"""
    db = SessionLocal()
    
    try:
        # 创建爬取任务
        task = CrawlerTask(
            name="计算机学院政策爬取",
            target_url="https://cs.example.edu.cn/policies",
            crawl_rules=[
                {
                    'selector': 'article.policy',
                    'extract_fields': ['title', 'content', 'date'],
                    'follow_links': True,
                    'max_depth': 2
                }
            ],
            schedule="0 2 * * *",  # 每天凌晨2点执行
            status="active"
        )
        
        db.add(task)
        db.commit()
        db.refresh(task)
        
        print(f"✅ 创建爬取任务成功: {task.id}")
        print(f"   任务名称: {task.name}")
        print(f"   目标URL: {task.target_url}")
        print(f"   定时计划: {task.schedule}")
        
        return task.id
        
    finally:
        db.close()


def trigger_task_manually(task_id: str):
    """手动触发爬取任务"""
    print(f"\n🚀 手动触发爬取任务: {task_id}")
    
    # 异步执行任务（提交到Celery队列）
    result = execute_crawl_task.delay(task_id, max_pages=50)
    
    print(f"✅ 任务已提交到队列")
    print(f"   Celery任务ID: {result.id}")
    print(f"   任务状态: {result.state}")
    
    # 等待任务完成（可选）
    print("\n⏳ 等待任务完成...")
    task_result = result.get(timeout=300)  # 最多等待5分钟
    
    print(f"\n📊 任务执行结果:")
    print(f"   成功: {task_result['success']}")
    print(f"   爬取页面: {task_result['pages_crawled']}")
    print(f"   新建文档: {task_result['documents_created']}")
    print(f"   更新文档: {task_result['documents_updated']}")
    print(f"   耗时: {task_result['duration']:.2f}秒")
    
    if task_result['errors']:
        print(f"   错误: {task_result['errors']}")


def trigger_all_tasks():
    """触发所有活跃任务"""
    print("\n🚀 触发所有活跃任务")
    
    # 异步执行所有任务
    result = crawl_all_active_tasks.delay(max_pages=50)
    
    print(f"✅ 所有任务已提交到队列")
    print(f"   Celery任务ID: {result.id}")
    
    # 等待任务完成
    print("\n⏳ 等待所有任务完成...")
    summary = result.get(timeout=600)  # 最多等待10分钟
    
    print(f"\n📊 执行结果汇总:")
    print(f"   总任务数: {summary['total_tasks']}")
    print(f"   成功: {summary['successful_tasks']}")
    print(f"   失败: {summary['failed_tasks']}")
    print(f"   总耗时: {summary['duration']:.2f}秒")


def schedule_task_with_cron(task_id: str):
    """根据cron表达式调度任务"""
    print(f"\n⏰ 根据cron表达式调度任务: {task_id}")
    
    result = schedule_task_by_cron.delay(task_id)
    
    print(f"✅ 任务已调度")
    print(f"   Celery任务ID: {result.id}")


def check_task_status(celery_task_id: str):
    """检查Celery任务状态"""
    from celery.result import AsyncResult
    from app.tasks import celery_app
    
    print(f"\n🔍 检查任务状态: {celery_task_id}")
    
    result = AsyncResult(celery_task_id, app=celery_app)
    
    print(f"   状态: {result.state}")
    print(f"   就绪: {result.ready()}")
    print(f"   成功: {result.successful()}")
    
    if result.ready():
        if result.successful():
            print(f"   结果: {result.result}")
        else:
            print(f"   错误: {result.info}")


def main():
    """主函数"""
    print("=" * 60)
    print("Celery定时任务使用示例")
    print("=" * 60)
    
    # 1. 创建示例任务
    print("\n1️⃣  创建示例爬取任务")
    task_id = create_sample_task()
    
    # 2. 手动触发任务
    print("\n2️⃣  手动触发爬取任务")
    try:
        trigger_task_manually(task_id)
    except Exception as e:
        print(f"❌ 触发任务失败: {e}")
        print("   提示: 请确保Celery worker正在运行")
        print("   启动命令: celery -A app.tasks worker --loglevel=info")
    
    # 3. 触发所有活跃任务
    print("\n3️⃣  触发所有活跃任务")
    try:
        trigger_all_tasks()
    except Exception as e:
        print(f"❌ 触发所有任务失败: {e}")
    
    print("\n" + "=" * 60)
    print("示例完成")
    print("=" * 60)
    
    print("\n💡 提示:")
    print("   - 启动Celery worker: celery -A app.tasks worker --loglevel=info")
    print("   - 启动Celery Beat: celery -A app.tasks beat --loglevel=info")
    print("   - 查看任务状态: celery -A app.tasks inspect active")
    print("   - 查看定时任务: celery -A app.tasks inspect scheduled")


if __name__ == "__main__":
    main()
