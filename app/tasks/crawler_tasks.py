"""
爬虫Celery任务
需求: 5.1, 5.5

实现定时爬取和手动触发爬取任务
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

from celery import Task
from sqlalchemy.orm import Session

from app.tasks import celery_app
from app.database import SessionLocal
from app.models.crawler_task import CrawlerTask
from app.models.system_config import SystemConfig
from app.config import settings
from app.services.crawler import CrawlerService
from app.services.knowledge_base import KnowledgeBaseService


logger = logging.getLogger(__name__)


class DatabaseTask(Task):
    """
    带数据库会话管理的Celery任务基类
    """
    _db: Optional[Session] = None
    
    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db
    
    def after_return(self, *args, **kwargs):
        """任务完成后清理数据库连接"""
        if self._db is not None:
            self._db.close()
            self._db = None


@celery_app.task(
    bind=True,
    base=DatabaseTask,
    name='app.tasks.crawler_tasks.execute_crawl_task',
    max_retries=3,
    default_retry_delay=300  # 5分钟后重试
)
def execute_crawl_task(self, task_id: str, max_pages: int = 100, seed_urls: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    执行单个爬取任务
    """
    return run_crawl_logic(task_id, self.db, max_pages, seed_urls)


def run_crawl_logic(task_id: str, db: Session, max_pages: int = 100, seed_urls: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    执行爬取任务的核心逻辑
    
    Args:
        task_id: 爬虫任务ID
        db: 数据库会话
        max_pages: 最大爬取页面数
        
    Returns:
        Dict: 执行结果
    """
    start_time = datetime.utcnow()
    logger.info(f"开始执行爬取任务: {task_id}")
    
    # 初始化历史记录变量
    history_record = None
    
    try:
        # 获取任务配置
        db_task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
        
        if not db_task:
            error_msg = f"爬虫任务不存在: {task_id}"
            logger.error(error_msg)
            return {
                'task_id': task_id,
                'task_name': 'Unknown',
                'success': False,
                'pages_crawled': 0,
                'documents_created': 0,
                'documents_updated': 0,
                'errors': [error_msg],
                'start_time': start_time.isoformat(),
                'end_time': datetime.utcnow().isoformat(),
                'duration': 0.0
            }
        
        # 检查任务状态
        if db_task.status != 'active':
            logger.warning(f"任务状态不是active，跳过执行: {task_id} (status: {db_task.status})")
            return {
                'task_id': task_id,
                'task_name': db_task.name,
                'success': False,
                'pages_crawled': 0,
                'documents_created': 0,
                'documents_updated': 0,
                'errors': [f"任务状态不是active: {db_task.status}"],
                'start_time': start_time.isoformat(),
                'end_time': datetime.utcnow().isoformat(),
                'duration': 0.0
            }
        
        # 更新任务状态为运行中
        db_task.status = 'running'
        db_task.last_run_time = start_time
        
        # 创建历史记录（立即创建，以便前端能查询到进度）
        from app.models.crawl_history import CrawlHistory
        import json
        
        # 序列化配置快照
        config_snapshot = {
            'max_pages': max_pages,
            'task_type': db_task.task_type,
            'seed_urls': seed_urls,
            'max_depth': db_task.max_depth
        }
        
        history_record = CrawlHistory(
            task_id=db_task.id,
            status='running',
            start_time=start_time,
            config_snapshot=config_snapshot
        )
        db.add(history_record)
        db.commit()
        db.refresh(history_record)
        
        # 创建服务实例
        kb_service = KnowledgeBaseService(db)
        
        # 定义通用进度回调
        async def crawl_progress_callback(stats: Dict[str, Any]):
            """
            爬虫进度回调
            
            Args:
                stats: 当前统计数据
                {
                    'pages_crawled': int,
                    'documents_created': int,
                    'documents_updated': int,
                    'errors': List[str]
                }
            """
            try:
                # 重新查询以确保对象关联到当前会话（如果会话被重置）
                # 注意：这里假设db会话在回调执行期间是有效的
                # 更新历史记录
                history_record.pages_crawled = stats.get('pages_crawled', 0)
                history_record.documents_created = stats.get('documents_created', 0)
                history_record.documents_updated = stats.get('documents_updated', 0)
                
                # 如果有新错误，追加到日志
                current_errors = stats.get('errors', [])
                if current_errors and len(current_errors) > history_record.errors_count:
                    # 追加新错误 (简单实现：全量更新错误日志)
                    # 实际生产中可能需要更精细的增量更新
                    history_record.errors_count = len(current_errors)
                    # 构造错误日志结构
                    error_logs = [{'error': err, 'time': datetime.utcnow().isoformat()} for err in current_errors]
                    history_record.error_logs = error_logs
                
                # 更新最后修改时间
                history_record.updated_at = datetime.utcnow()
                db.commit()
                
            except Exception as e:
                logger.error(f"进度回调更新失败: {e}")
                # 回调失败不应中断主流程
        
        # 执行爬取（使用异步上下文管理器）
        import asyncio
        from app.services.security_scanner import SecurityScanner
        
        async def run_crawler():
            logger.info(f"Starting run_crawler for task: {db_task.name}, type: {db_task.task_type}")
            try:
                # 安全信息检索任务
                if db_task.task_type == 'security':
                    logger.info("Initializing SecurityScanner...")
                    try:
                        scanner = SecurityScanner()
                    except Exception as e:
                        logger.error(f"Failed to init SecurityScanner: {e}")
                        raise
                        
                    # 转换配置参数
                    include_subdomains = False # 默认不扫描子域名，除非有专门配置
                    check_external_links = bool(db_task.include_external_links)
                    
                    logger.info(f"Calling scan_site for {db_task.target_url} with max_pages={max_pages}")
                    
                    # 定义进度回调
                    async def progress_callback(progress_data):
                        try:
                            # 添加目标域名信息
                            progress_data['target_domain'] = db_task.target_url
                             # 动态导入以避免循环引用
                            from app.api.query_agent import update_security_task_progress
                            await update_security_task_progress(str(task_id), progress_data)
                            
                            # 同时更新历史记录（如果适用）
                            if history_record:
                                scanned_count = progress_data.get('scanned_count', 0)
                                if scanned_count > 0:
                                    history_record.pages_crawled = scanned_count
                                    db.commit()
                                    
                        except Exception as e:
                            logger.error(f"Failed to update task progress: {e}")

                    # 执行安全扫描
                    try:
                        scan_result = await scanner.scan_site(
                            domain=db_task.target_url,
                            max_pages=max_pages,
                            check_external_links=check_external_links,
                            include_subdomains=include_subdomains,
                            db=db,
                            progress_callback=progress_callback
                        )
                        logger.info(f"Scan finished. Status: {scan_result.status}, Pages: {scan_result.pages_scanned}, Error: {scan_result.error}")
                        
                        # 保存安全扫描报告
                        try:
                            from app.models.security_report import SecurityReport
                            
                            # 转换问题列表
                            issues_data = [i.to_dict() for i in scan_result.issues]
                            
                            # 检查是否存在旧报告
                            existing_report = db.query(SecurityReport).filter(SecurityReport.domain == db_task.target_url).first()
                            
                            if existing_report:
                                # 更新旧报告
                                existing_report.task_id = str(task_id)
                                existing_report.status = scan_result.status
                                existing_report.start_time = scan_result.scan_start
                                existing_report.end_time = scan_result.scan_end or datetime.utcnow()
                                existing_report.pages_crawled = scan_result.pages_scanned
                                existing_report.issues_count = len(scan_result.issues)
                                existing_report.external_links_count = len(scan_result.external_links)
                                existing_report.issues = issues_data
                                existing_report.external_links = scan_result.external_links
                                existing_report.scanned_pages = scan_result.search_results
                                existing_report.issues_summary = scan_result._get_issues_summary()
                                # 更新创建时间以便排序
                                existing_report.created_at = datetime.now()
                                
                                logger.info(f"Updated existing security report for {db_task.target_url}")
                            else:
                                # 创建新报告
                                report = SecurityReport(
                                    task_id=str(task_id),
                                    domain=db_task.target_url,
                                    status=scan_result.status,
                                    start_time=scan_result.scan_start,
                                    end_time=scan_result.scan_end or datetime.utcnow(),
                                    pages_scanned=scan_result.pages_scanned,
                                    issues_count=len(scan_result.issues),
                                    external_links_count=len(scan_result.external_links),
                                    issues=issues_data,
                                    external_links=scan_result.external_links,
                                    scanned_pages=scan_result.search_results,
                                    issues_summary=scan_result._get_issues_summary()
                                )
                                db.add(report)
                                logger.info(f"Created new security report for {db_task.target_url}")
                                
                            db.commit()
                            logger.info(f"Security report saved for task {task_id}")
                        except Exception as save_error:
                            logger.error(f"Failed to save security report: {save_error}", exc_info=True)
                        
                        # 转换已扫描页面数
                        return {
                            'success': scan_result.status == 'completed',
                            'pages_crawled': scan_result.pages_scanned,
                            'documents_created': 0, # 安全扫描通常不生成知识库文档
                            'documents_updated': 0,
                            'errors': [scan_result.error] if scan_result.error else []
                        }
                    except Exception as e:
                        logger.error(f"Error during scan_site: {e}", exc_info=True)
                        raise
                
                # 全网检索任务
                elif db_task.task_type == 'keyword':
                    logger.info(f"Processing keyword search task for: {db_task.search_keywords}")
                    from app.services.web_search import WebSearchService, SearchProvider
                    
                    # 获取数据库中的搜索引擎配置
                    search_config = {}
                    try:
                        config_items = db.query(SystemConfig).filter(SystemConfig.category == 'search').all()
                        for item in config_items:
                            search_config[item.key] = item.value
                    except Exception as e:
                        logger.error(f"Failed to load system settings: {e}")
                    
                    # 提取配置，优先使用数据库配置，回退到系统默认
                    provider_str = search_config.get('provider', settings.web_search_provider)
                    searxng_url = search_config.get('searxng_url', settings.searxng_base_url)
                    tavily_key = search_config.get('tavily_key', settings.tavily_api_key)
                    
                    # 尝试转换provider
                    try:
                        provider = SearchProvider(provider_str)
                    except ValueError:
                        logger.warning(f"Invalid search provider in DB: {provider_str}, using default")
                        provider = SearchProvider(settings.web_search_provider)

                    logger.info(f"Using search provider: {provider}, URL: {searxng_url}")

                    # 执行搜索获取种子URL
                    seed_urls_local = []
                    try:
                        async with WebSearchService(
                            provider=provider,
                            searxng_base_url=searxng_url,
                            tavily_api_key=tavily_key
                        ) as search_service:
                            search_results = await search_service.search(
                                query=db_task.search_keywords,
                                max_results=20  # 获取前20个结果
                            )
                            
                            # 提取URL作为爬虫种子
                            seed_urls_local = [r.url for r in search_results]
                            logger.info(f"keyword search found {len(seed_urls_local)} seed URLs")

                            # 立即保存搜索结果到知识库（确保即使爬取失败也能看到搜索结果）
                            try:
                                await search_service.save_search_results_to_kb(
                                    results=search_results,
                                    kb_service=kb_service,
                                    query=db_task.search_keywords
                                )
                            except Exception as save_err:
                                logger.error(f"Failed to save initial search results: {save_err}")
                            
                    except Exception as e:
                        logger.error(f"Web search failed: {e}")
                        if not seed_urls_local:
                            if seed_urls: # 如果外部传入了seed_urls，可以使用
                                seed_urls_local = seed_urls
                            else:
                                raise Exception(f"Failed to get seed URLs from web search: {e}")
                    
                    # 使用种子URL执行爬取
                    logger.info("Starting CrawlerService with seed URLs...")
                    async with CrawlerService(kb_service) as crawler:
                        return await crawler.execute_crawl_task(
                            db_task, 
                            max_pages=max_pages, 
                            seed_urls=seed_urls_local,
                            source_type='web_search',
                            progress_callback=crawl_progress_callback # 传递进度回调
                        )

                # 普通URL爬取任务
                else:
                    logger.info("Starting standard CrawlerService...")
                    async with CrawlerService(kb_service) as crawler:
                        return await crawler.execute_crawl_task(
                            db_task, 
                            max_pages=max_pages,
                            progress_callback=crawl_progress_callback # 传递进度回调
                        )
                        
            except Exception as e:
                logger.error(f"Error inside run_crawler: {str(e)}", exc_info=True)
                raise
        
        # 在新的事件循环中运行
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 如果已经在事件循环中（例如在FastAPI中），创建新循环可能有问题
                import nest_asyncio
                nest_asyncio.apply()
                result = loop.run_until_complete(run_crawler())
            else:
                result = loop.run_until_complete(run_crawler())
        except RuntimeError:
            # 如果没有事件循环，创建一个
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(run_crawler())
            finally:
                loop.close()
        
        # 更新任务状态
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        if result['success']:
            db_task.status = 'active'
            logger.info(
                f"爬取任务完成: {db_task.name}, "
                f"爬取页面: {result['pages_crawled']}, "
                f"新建文档: {result['documents_created']}, "
                f"更新文档: {result['documents_updated']}, "
                f"耗时: {duration:.2f}秒"
            )
            
            # 更新历史记录为完成
            if history_record:
                history_record.complete(
                    documents_created=result['documents_created'],
                    documents_updated=result['documents_updated']
                )
                history_record.pages_crawled = result['pages_crawled']
                history_record.crawled_urls = history_record.crawled_urls or [] # 确保不为空
                # TODO: 可以在这里添加详细的 crawled_urls 列表
        else:
            db_task.status = 'failed'
            logger.error(f"爬取任务失败: {db_task.name}, 错误: {result['errors']}")
            
            # 更新历史记录为失败
            if history_record:
                error_msg = "; ".join(result['errors']) if result['errors'] else "Unknown error"
                history_record.fail(error=error_msg)
        
        db.commit()
        
        # 返回结果
        return {
            'task_id': task_id,
            'task_name': db_task.name,
            'success': result['success'],
            'pages_crawled': result['pages_crawled'],
            'documents_created': result['documents_created'],
            'documents_updated': result['documents_updated'],
            'errors': result['errors'],
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration': duration
        }
        
    except Exception as e:
        error_msg = f"执行爬取任务异常: {str(e)}"
        logger.exception(error_msg)
        
        # 更新任务状态为失败
        try:
            db_task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
            if db_task:
                db_task.status = 'failed'
                db.commit()
                
            # 更新历史记录为失败
            if history_record:
                history_record.fail(error=str(e))
                db.commit()
        except Exception as db_error:
            logger.error(f"更新任务状态失败: {str(db_error)}")
        
        # 抛出异常以便Celery重试（但这在同步调用中可能不是预期的，需要调用者处理）
        if isinstance(db, Session): # 简单的检测
             raise e
        
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        return {
            'task_id': task_id,
            'task_name': db_task.name if db_task else 'Unknown',
            'success': False,
            'pages_crawled': 0,
            'documents_created': 0,
            'documents_updated': 0,
            'errors': [error_msg],
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration': duration
        }


@celery_app.task(
    bind=True,
    base=DatabaseTask,
    name='app.tasks.crawler_tasks.crawl_all_active_tasks'
)
def crawl_all_active_tasks(self, max_pages: int = 100) -> Dict[str, Any]:
    """
    执行所有活跃的爬取任务
    
    Args:
        max_pages: 每个任务的最大爬取页面数
        
    Returns:
        Dict: 执行结果汇总
        {
            'total_tasks': int,
            'successful_tasks': int,
            'failed_tasks': int,
            'task_results': List[Dict]
        }
    """
    start_time = datetime.utcnow()
    logger.info("开始执行所有活跃的爬取任务")
    
    try:
        # 查询所有活跃任务
        active_tasks = self.db.query(CrawlerTask).filter(
            CrawlerTask.status == 'active'
        ).all()
        
        logger.info(f"找到 {len(active_tasks)} 个活跃任务")
        
        results = []
        successful_count = 0
        failed_count = 0
        
        # 逐个执行任务
        for task in active_tasks:
            try:
                # 调用单个任务执行函数
                result = execute_crawl_task(task.id, max_pages=max_pages)
                results.append(result)
                
                if result['success']:
                    successful_count += 1
                else:
                    failed_count += 1
                    
            except Exception as e:
                logger.error(f"执行任务失败 {task.id}: {str(e)}")
                failed_count += 1
                results.append({
                    'task_id': task.id,
                    'task_name': task.name,
                    'success': False,
                    'errors': [str(e)]
                })
        
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        summary = {
            'total_tasks': len(active_tasks),
            'successful_tasks': successful_count,
            'failed_tasks': failed_count,
            'task_results': results,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration': duration
        }
        
        logger.info(
            f"所有任务执行完成: 总数={len(active_tasks)}, "
            f"成功={successful_count}, 失败={failed_count}, "
            f"耗时={duration:.2f}秒"
        )
        
        return summary
        
    except Exception as e:
        error_msg = f"执行所有任务异常: {str(e)}"
        logger.exception(error_msg)
        
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        return {
            'total_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'task_results': [],
            'errors': [error_msg],
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration': duration
        }


@celery_app.task(
    bind=True,
    base=DatabaseTask,
    name='app.tasks.crawler_tasks.schedule_task_by_cron'
)
def schedule_task_by_cron(self, task_id: str) -> Dict[str, Any]:
    """
    根据cron表达式调度任务
    
    这个任务会被Celery Beat根据任务的cron表达式定期调用
    
    Args:
        task_id: 爬虫任务ID
        
    Returns:
        Dict: 调度结果
    """
    logger.info(f"根据cron表达式调度任务: {task_id}")
    
    try:
        # 获取任务配置
        db_task = self.db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
        
        if not db_task:
            error_msg = f"任务不存在: {task_id}"
            logger.error(error_msg)
            return {
                'success': False,
                'error': error_msg
            }
        
        # 检查任务状态
        if db_task.status != 'active':
            logger.warning(f"任务状态不是active，跳过调度: {task_id}")
            return {
                'success': False,
                'error': f"任务状态不是active: {db_task.status}"
            }
        
        # 异步执行爬取任务
        result = execute_crawl_task.delay(task_id)
        
        logger.info(f"任务已提交到队列: {task_id}, celery_task_id={result.id}")
        
        return {
            'success': True,
            'task_id': task_id,
            'celery_task_id': result.id,
            'message': '任务已提交到队列'
        }
        
    except Exception as e:
        error_msg = f"调度任务异常: {str(e)}"
        logger.exception(error_msg)
        return {
            'success': False,
            'error': error_msg
        }
