"""
爬虫任务单元测试
需求: 5.1, 5.5

测试Celery定时任务和手动触发功能
"""

import pytest
from unittest.mock import Mock, patch, MagicMock, PropertyMock
from datetime import datetime

from app.models.crawler_task import CrawlerTask


class TestCrawlerTasksBasic:
    """测试爬虫任务基本功能"""
    
    def test_task_import(self):
        """测试任务模块导入"""
        from app.tasks import celery_app
        from app.tasks.crawler_tasks import (
            execute_crawl_task,
            crawl_all_active_tasks,
            schedule_task_by_cron
        )
        
        assert celery_app is not None
        assert execute_crawl_task is not None
        assert crawl_all_active_tasks is not None
        assert schedule_task_by_cron is not None
    
    def test_celery_app_config(self):
        """测试Celery应用配置"""
        from app.tasks import celery_app
        
        assert celery_app.conf.task_serializer == 'json'
        assert celery_app.conf.accept_content == ['json']
        assert celery_app.conf.result_serializer == 'json'
        assert celery_app.conf.timezone == 'Asia/Shanghai'
    
    def test_celery_beat_schedule(self):
        """测试Celery Beat定时任务配置"""
        from app.tasks import celery_app
        
        assert 'crawl-all-tasks-daily' in celery_app.conf.beat_schedule
        schedule = celery_app.conf.beat_schedule['crawl-all-tasks-daily']
        assert schedule['task'] == 'app.tasks.crawler_tasks.crawl_all_active_tasks'
        assert schedule['schedule'] == 3600.0 * 24


class TestExecuteCrawlTaskMocked:
    """测试单个爬取任务执行（使用Mock）"""
    
    @patch('app.tasks.crawler_tasks.CrawlerService')
    @patch('app.tasks.crawler_tasks.KnowledgeBaseService')
    @patch('app.tasks.crawler_tasks.DatabaseTask.db', new_callable=PropertyMock)
    def test_execute_task_success_mocked(self, mock_db, mock_kb_service, mock_crawler_service, test_db_session):
        """测试成功执行爬取任务（完全Mock）"""
        from app.tasks.crawler_tasks import execute_crawl_task
        
        # 创建测试任务
        task = CrawlerTask(
            id="test-task-1",
            name="测试任务",
            target_url="https://example.com",
            crawl_rules=[{
                'selector': 'body',
                'extract_fields': ['title', 'content'],
                'follow_links': False,
                'max_depth': 1
            }],
            schedule="0 2 * * *",
            status="active"
        )
        test_db_session.add(task)
        test_db_session.commit()
        
        # Mock数据库会话
        mock_db.return_value = test_db_session
        
        # Mock爬虫服务
        mock_instance = MagicMock()
        mock_instance.__aenter__.return_value = mock_instance
        mock_instance.__aexit__.return_value = None
        mock_instance.execute_crawl_task.return_value = {
            'success': True,
            'pages_crawled': 10,
            'documents_created': 5,
            'documents_updated': 3,
            'errors': []
        }
        mock_crawler_service.return_value = mock_instance
        
        # 执行任务
        result = execute_crawl_task('test-task-1', max_pages=100)
        
        # 验证结果
        assert result['success'] is True
        assert result['task_id'] == 'test-task-1'
        assert result['task_name'] == '测试任务'
        assert result['pages_crawled'] == 10
        assert result['documents_created'] == 5
        assert result['documents_updated'] == 3
        assert len(result['errors']) == 0
    
    @patch('app.tasks.crawler_tasks.DatabaseTask.db', new_callable=PropertyMock)
    def test_execute_task_not_found(self, mock_db, test_db_session):
        """测试任务不存在的情况"""
        from app.tasks.crawler_tasks import execute_crawl_task
        
        # Mock数据库会话
        mock_db.return_value = test_db_session
        
        result = execute_crawl_task('non-existent-task')
        
        assert result['success'] is False
        assert '不存在' in result['errors'][0]
    
    @patch('app.tasks.crawler_tasks.DatabaseTask.db', new_callable=PropertyMock)
    def test_execute_task_not_active(self, mock_db, test_db_session):
        """测试任务状态不是active的情况"""
        from app.tasks.crawler_tasks import execute_crawl_task
        
        # 创建暂停的任务
        task = CrawlerTask(
            id="test-task-2",
            name="暂停任务",
            target_url="https://example.com",
            crawl_rules=[{
                'selector': 'body',
                'extract_fields': ['title'],
                'follow_links': False,
                'max_depth': 1
            }],
            schedule="0 2 * * *",
            status="paused"
        )
        test_db_session.add(task)
        test_db_session.commit()
        
        # Mock数据库会话
        mock_db.return_value = test_db_session
        
        result = execute_crawl_task('test-task-2')
        
        assert result['success'] is False
        assert 'active' in result['errors'][0]


class TestScheduleTaskByCron:
    """测试根据cron表达式调度任务"""
    
    @patch('app.tasks.crawler_tasks.execute_crawl_task.delay')
    @patch('app.tasks.crawler_tasks.DatabaseTask.db', new_callable=PropertyMock)
    def test_schedule_task_success(self, mock_db, mock_delay, test_db_session):
        """测试成功调度任务"""
        from app.tasks.crawler_tasks import schedule_task_by_cron
        
        # 创建测试任务
        task = CrawlerTask(
            id="test-task-cron",
            name="定时任务",
            target_url="https://example.com",
            crawl_rules=[{
                'selector': 'body',
                'extract_fields': ['title'],
                'follow_links': False,
                'max_depth': 1
            }],
            schedule="0 2 * * *",
            status="active"
        )
        test_db_session.add(task)
        test_db_session.commit()
        
        # Mock数据库会话
        mock_db.return_value = test_db_session
        
        # Mock execute_crawl_task.delay
        mock_result = Mock()
        mock_result.id = 'celery-task-123'
        mock_delay.return_value = mock_result
        
        result = schedule_task_by_cron('test-task-cron')
        
        assert result['success'] is True
        assert result['task_id'] == 'test-task-cron'
        assert result['celery_task_id'] == 'celery-task-123'
        
        # 验证调用了delay方法
        mock_delay.assert_called_once_with('test-task-cron')
    
    @patch('app.tasks.crawler_tasks.DatabaseTask.db', new_callable=PropertyMock)
    def test_schedule_task_not_found(self, mock_db, test_db_session):
        """测试任务不存在的情况"""
        from app.tasks.crawler_tasks import schedule_task_by_cron
        
        # Mock数据库会话
        mock_db.return_value = test_db_session
        
        result = schedule_task_by_cron('non-existent-task')
        
        assert result['success'] is False
        assert '不存在' in result['error']


class TestCrawlerAPI:
    """测试爬虫API端点"""
    
    @patch('app.tasks.crawler_tasks.execute_crawl_task.delay')
    def test_trigger_crawl_task_api(self, mock_delay, test_client, test_db_session):
        """测试手动触发爬取任务API"""
        # 创建测试任务
        task = CrawlerTask(
            id="test-task-api",
            name="API测试任务",
            target_url="https://example.com",
            crawl_rules=[{
                'selector': 'body',
                'extract_fields': ['title'],
                'follow_links': False,
                'max_depth': 1
            }],
            schedule="0 2 * * *",
            status="active"
        )
        test_db_session.add(task)
        test_db_session.commit()
        
        # Mock Celery任务
        mock_result = Mock()
        mock_result.id = 'celery-task-456'
        mock_delay.return_value = mock_result
        
        # 调用API
        response = test_client.post(
            f"/api/crawler/tasks/test-task-api/trigger",
            json={"max_pages": 50}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data['success'] is True
        assert data['task_id'] == 'test-task-api'
        assert data['celery_task_id'] == 'celery-task-456'
    
    def test_get_task_status_api(self, test_client, test_db_session):
        """测试获取任务状态API"""
        # 创建测试任务
        task = CrawlerTask(
            id="test-task-status",
            name="状态测试任务",
            target_url="https://example.com",
            crawl_rules=[{
                'selector': 'body',
                'extract_fields': ['title'],
                'follow_links': False,
                'max_depth': 1
            }],
            schedule="0 2 * * *",
            status="active"
        )
        test_db_session.add(task)
        test_db_session.commit()
        
        # 调用API
        response = test_client.get(f"/api/crawler/tasks/test-task-status/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data['task_id'] == 'test-task-status'
        assert data['task_name'] == '状态测试任务'
        assert data['status'] == 'active'
        assert data['target_url'] == 'https://example.com'
    
    def test_list_crawler_tasks_api(self, test_client, test_db_session):
        """测试列出所有爬取任务API"""
        # 创建多个测试任务
        for i in range(3):
            task = CrawlerTask(
                id=f"test-task-list-{i}",
                name=f"列表测试任务{i}",
                target_url=f"https://example{i}.com",
                crawl_rules=[{
                    'selector': 'body',
                    'extract_fields': ['title'],
                    'follow_links': False,
                    'max_depth': 1
                }],
                schedule="0 2 * * *",
                status="active" if i < 2 else "paused"
            )
            test_db_session.add(task)
        test_db_session.commit()
        
        # 调用API（不过滤）
        response = test_client.get("/api/crawler/tasks")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        
        # 调用API（过滤active状态）
        response = test_client.get("/api/crawler/tasks?status=active")
        assert response.status_code == 200
        data = response.json()
        active_tasks = [t for t in data if t['status'] == 'active']
        assert len(active_tasks) >= 2
