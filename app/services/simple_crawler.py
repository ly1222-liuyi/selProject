"""
简单爬虫服务（不依赖浏览器）
用于Windows系统，避免asyncio子进程问题
"""

import logging
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse, urljoin
import time

# Playwright 可用性检查
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)

from app.models.crawler_task import CrawlerTask
from app.models.policy_document import PolicyDocument
from app.schemas.policy_document import PolicyDocumentCreate
from app.services.knowledge_base import KnowledgeBaseService
from app.services.url_filter import URLFilterService


logger = logging.getLogger(__name__)


class SimpleCrawlerService:
    """
    简单爬虫服务（基于requests + BeautifulSoup）
    不需要浏览器，完全兼容Windows
    支持爬取过程中的停止控制
    """
    
    # 类级别的停止标志字典（用于跟踪多个爬虫实例）
    _stop_flags = {}
    # 类级别的进度字典（用于实时更新爬取进度）
    _progress = {}
    
    def __init__(self, kb_service: KnowledgeBaseService, max_retries: int = 3, task_id: Optional[str] = None, progress_callback=None):
        """
        初始化简单爬虫服务
        
        Args:
            kb_service: 知识库服务实例
            max_retries: 最大重试次数
            task_id: 任务ID（用于停止控制）
            progress_callback: 进度回调函数，签名为 callback(pages_crawled, documents_created, documents_updated, current_url)
        """
        self.kb_service = kb_service
        self.max_retries = max_retries
        self.failed_urls = []
        self.access_denied_urls = set()  # 记录访问受限的URL，避免重复尝试
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # 任务ID和停止标志
        self.task_id = task_id or f"crawler_{id(self)}"
        self.progress_callback = progress_callback
    
    @classmethod
    def get_progress(cls, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务的实时进度
        
        Args:
            task_id: 任务ID
            
        Returns:
            进度信息字典，包含 pages_crawled, documents_created, documents_updated, current_url
        """
        return cls._progress.get(task_id)
    
    @classmethod
    def stop_task(cls, task_id: str) -> None:
        """
        停止指定任务的爬取
        
        Args:
            task_id: 任务ID
        """
        cls._stop_flags[task_id] = True
        logger.info(f"收到停止信号，任务ID: {task_id}")
    
    @classmethod
    def is_stopped(cls, task_id: str) -> bool:
        """
        检查任务是否已被停止
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否已停止
        """
        return cls._stop_flags.get(task_id, False)
    
    def execute_crawl_task(
        self,
        task: CrawlerTask,
        max_pages: int = 100
    ) -> Dict[str, Any]:
        """
        执行爬取任务
        
        Args:
            task: 爬虫任务对象
            max_pages: 最大爬取页面数（可被任务配置覆盖）
            
        Returns:
            Dict: 执行结果统计
        """
        logger.info(f"开始执行爬取任务: {task.name} (task_id: {self.task_id})")
        
        # 重置停止标志
        self._stop_flags[self.task_id] = False
        
        # 初始化进度
        self._progress[self.task_id] = {
            'pages_crawled': 0,
            'documents_created': 0,
            'documents_updated': 0,
            'documents_skipped': 0,
            'current_url': task.target_url
        }
        
        result = {
            'success': True,
            'pages_crawled': 0,
            'documents_created': 0,
            'documents_updated': 0,
            'documents_skipped': 0,
            'errors': [],
            'stopped': False,
            'skipped_urls': []
        }
        
        try:
            # 获取爬取配置（优先使用任务配置，否则使用默认值）
            crawl_mode = getattr(task, 'crawl_mode', 'recursive') or 'recursive'
            task_max_depth = getattr(task, 'max_depth', 3) or 3
            task_max_pages = getattr(task, 'max_pages', max_pages) or max_pages
            request_interval = getattr(task, 'request_interval', 1000) or 1000
            url_include_patterns = getattr(task, 'url_include_patterns', []) or []
            url_exclude_patterns = getattr(task, 'url_exclude_patterns', []) or []
            
            # 外部链接配置
            include_external_links = getattr(task, 'include_external_links', 1)
            if include_external_links is None:
                include_external_links = 1
            include_external_links = bool(include_external_links)
            external_link_depth = getattr(task, 'external_link_depth', 0) or 0
            
            # 统一 max_pages 语义：<= 0 表示不限页数。
            positive_limits = [
                limit for limit in (task_max_pages, max_pages)
                if isinstance(limit, int) and limit > 0
            ]
            effective_max_pages = min(positive_limits) if positive_limits else 0
            
            # 初始化URL过滤器
            url_filter = URLFilterService(
                include_patterns=url_include_patterns,
                exclude_patterns=url_exclude_patterns,
                use_default_excludes=True
            )
            
            # 判断是否递归爬取
            follow_links = crawl_mode == 'recursive'
            max_depth = task_max_depth if follow_links else 0
            
            logger.info(
                f"爬取配置: mode={crawl_mode}, max_depth={max_depth}, "
                f"max_pages={'unlimited' if effective_max_pages <= 0 else effective_max_pages}, interval={request_interval}ms, "
                f"include_external={include_external_links}, external_depth={external_link_depth}"
            )
            
            # 爬取起始URL
            # 格式: (url, depth, is_external)
            urls_to_crawl = [(task.target_url, 0, False)]
            crawled_urls = set()
            # 记录外部域名的爬取深度
            external_domain_depths = {}  # {domain: current_depth}
            
            while urls_to_crawl and (effective_max_pages <= 0 or result['pages_crawled'] < effective_max_pages):
                # 检查是否收到停止信号
                if self._stop_flags.get(self.task_id, False):
                    logger.info(f"爬取任务已被用户中止: {task.name}")
                    result['stopped'] = True
                    break
                
                url, depth, is_external = urls_to_crawl.pop(0)
                
                # 检查是否已爬取
                if url in crawled_urls:
                    continue
                
                # 检查是否是已知的访问受限URL，直接跳过
                if url in self.access_denied_urls:
                    logger.debug(f"跳过已知访问受限的URL: {url}")
                    continue
                
                # 检查深度限制
                if is_external:
                    # 外部链接使用外部链接深度限制
                    link_domain = urlparse(url).netloc
                    current_external_depth = external_domain_depths.get(link_domain, 0)
                    if current_external_depth > external_link_depth:
                        logger.debug(f"跳过外部URL（超过外部链接深度{external_link_depth}）: {url}")
                        result['skipped_urls'].append({'url': url, 'reason': f'超过外部链接深度{external_link_depth}'})
                        continue
                else:
                    # 内部链接使用普通深度限制
                    if depth > max_depth:
                        logger.info(f"跳过URL（超过最大深度{max_depth}）: {url}")
                        result['skipped_urls'].append({'url': url, 'reason': f'超过最大深度{max_depth}'})
                        continue
                
                # 检查URL过滤规则（起始URL不过滤）
                if depth > 0 and not url_filter.should_crawl(url):
                    skip_reason = url_filter.get_skip_reason(url)
                    logger.debug(f"跳过URL（过滤规则）: {url}, 原因: {skip_reason}")
                    result['skipped_urls'].append({'url': url, 'reason': skip_reason})
                    continue
                
                # 更新当前正在爬取的URL
                self._progress[self.task_id]['current_url'] = url
                
                try:
                    # 爬取页面
                    page_result = self._crawl_page_with_retry(url)
                    
                    if page_result and page_result['success']:
                        crawled_urls.add(url)
                        result['pages_crawled'] += 1
                        
                        # 提取并保存文档
                        doc_result = self._extract_and_save_document(
                            url=url,
                            page_content=page_result['content'],
                            page_html=page_result['html'],
                            source_department=task.name
                        )
                        
                        if doc_result['created']:
                            result['documents_created'] += 1
                        elif doc_result['updated']:
                            result['documents_updated'] += 1
                        elif doc_result.get('skipped', False):
                            result['documents_skipped'] += 1
                        
                        # 更新实时进度
                        self._progress[self.task_id] = {
                            'pages_crawled': result['pages_crawled'],
                            'documents_created': result['documents_created'],
                            'documents_updated': result['documents_updated'],
                            'documents_skipped': result['documents_skipped'],
                            'current_url': url
                        }
                        
                        # 调用进度回调（如果有）
                        if self.progress_callback:
                            try:
                                self.progress_callback(
                                    result['pages_crawled'],
                                    result['documents_created'],
                                    result['documents_updated'],
                                    url
                                )
                            except Exception as cb_error:
                                logger.warning(f"进度回调失败: {cb_error}")
                        
                        # 提取链接（如果是递归模式且未达到最大深度）
                        if follow_links and depth < max_depth:
                            links_result = self._extract_links(
                                page_result['html'],
                                base_url=url,
                                include_external=include_external_links
                            )
                            
                            internal_urls = links_result['internal']
                            external_urls = links_result['external']
                            
                            # 添加内部链接到队列
                            added_count = 0
                            for new_url in internal_urls:
                                if new_url not in crawled_urls and new_url not in self.access_denied_urls:
                                    # 预先检查URL过滤规则
                                    if url_filter.should_crawl(new_url):
                                        urls_to_crawl.append((new_url, depth + 1, False))
                                        added_count += 1
                            
                            # 添加外部链接到队列（如果启用）
                            external_added = 0
                            if include_external_links:
                                for new_url in external_urls:
                                    if new_url not in crawled_urls and new_url not in self.access_denied_urls:
                                        link_domain = urlparse(new_url).netloc
                                        # 初始化外部域名深度为0
                                        if link_domain not in external_domain_depths:
                                            external_domain_depths[link_domain] = 0
                                        # 检查是否超过外部链接深度限制
                                        if external_domain_depths[link_domain] <= external_link_depth:
                                            urls_to_crawl.append((new_url, 0, True))
                                            external_added += 1
                            
                            logger.info(
                                f"从 {url} 发现 {len(internal_urls)} 个内部链接, {len(external_urls)} 个外部链接, "
                                f"添加 {added_count} 个内部链接, {external_added} 个外部链接到队列, "
                                f"当前深度: {depth}, 队列中待爬取: {len(urls_to_crawl)}"
                            )
                        
                        # 如果是外部链接，更新该域名的爬取深度
                        if is_external:
                            link_domain = urlparse(url).netloc
                            external_domain_depths[link_domain] = external_domain_depths.get(link_domain, 0) + 1
                    
                except Exception as e:
                    error_msg = f"爬取页面失败 {url}: {str(e)}"
                    logger.error(error_msg)
                    result['errors'].append(error_msg)
                
                # 限流：根据配置的请求间隔等待
                time.sleep(request_interval / 1000.0)
            
            logger.info(
                f"爬取任务完成: {task.name}, "
                f"爬取页面: {result['pages_crawled']}, "
                f"新建文档: {result['documents_created']}, "
                f"更新文档: {result['documents_updated']}, "
                f"跳过文档: {result['documents_skipped']}, "
                f"已停止: {result['stopped']}"
            )
            
        except Exception as e:
            error_msg = f"执行爬取任务失败: {str(e)}"
            logger.error(error_msg)
            result['success'] = False
            result['errors'].append(error_msg)
        finally:
            # 清理停止标志和进度（保留进度供最后一次查询）
            self._stop_flags.pop(self.task_id, None)
            # 注意：不清理 _progress，让状态API可以获取最终结果
        
        return result
    
    def _crawl_page(self, url: str) -> Optional[Dict[str, Any]]:
        """爬取单个页面"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # 确保正确的编码
            response.encoding = response.apparent_encoding or 'utf-8'
            
            # 解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 移除script和style标签
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 提取文本
            text = soup.get_text(separator='\n', strip=True)
            
            # 提取标题
            title = soup.title.string if soup.title else ""
            
            return {
                'success': True,
                'content': text,
                'html': response.text,
                'title': title
            }
            
        except requests.exceptions.HTTPError as e:
            # 检查是否是访问限制错误（403, 401等）
            if e.response is not None and e.response.status_code in [401, 403, 405]:
                logger.warning(f"页面访问受限（可能是访问限制）: {url}: HTTP {e.response.status_code}")
                # 返回特殊标记，表示不应该重试
                return {'success': False, 'error': 'access_denied', 'status_code': e.response.status_code}
            else:
                logger.error(f"爬取页面HTTP错误 {url}: {str(e)}")
                return None
        except Exception as e:
            logger.error(f"爬取页面异常 {url}: {str(e)}")
            return None
    
    def _fetch_with_playwright(self, url: str, is_mobile: bool = False) -> Optional[str]:
        """
        使用 Playwright 获取页面内容（同步方法）
        
        Args:
            url: 目标URL
            is_mobile: 是否使用移动端模拟
            
        Returns:
            Optional[str]: HTML内容，失败返回None
        """
        if not PLAYWRIGHT_AVAILABLE:
            logger.warning("Playwright 不可用，跳过增强爬取")
            return None
            
        try:
            with sync_playwright() as p:
                browser_args = ['--disable-blink-features=AutomationControlled']
                browser = p.chromium.launch(headless=True, args=browser_args)
                
                context_options = {
                    'ignore_https_errors': True,
                    'java_script_enabled': True,
                }
                
                if is_mobile:
                    context_options['viewport'] = {'width': 375, 'height': 812}
                    context_options['user_agent'] = 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
                else:
                    context_options['viewport'] = {'width': 1920, 'height': 1080}
                    context_options['user_agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                
                context = browser.new_context(**context_options)
                page = context.new_page()
                
                # 尝试多种加载策略
                strategies = ['domcontentloaded', 'commit']
                html_content = None
                
                for wait_until in strategies:
                    try:
                        logger.info(f"Playwright 策略 {wait_until}: {url}")
                        page.goto(url, wait_until=wait_until, timeout=30000)
                        time.sleep(1)  # 等待JS渲染
                        html_content = page.content()
                        if html_content and len(html_content) > 500:
                            logger.info(f"Playwright 成功获取内容: {len(html_content)} bytes from {url}")
                            break
                    except Exception as e:
                        logger.warning(f"{wait_until} 超时或失败: {e}")
                        continue
                
                browser.close()
                return html_content
                
        except Exception as e:
            logger.error(f"Playwright 爬取失败 {url}: {e}")
            return None
    
    def _crawl_page_with_retry(
        self,
        url: str,
        retry_count: int = 0
    ) -> Optional[Dict[str, Any]]:
        """带重试的爬取页面，支持 Playwright 智能回退"""
        try:
            result = self._crawl_page(url)
            
            # 如果是访问限制错误（403/401），尝试Playwright回退
            if result is not None and not result.get('success', True) and result.get('error') == 'access_denied':
                status_code = result.get('status_code', 'unknown')
                logger.info(f"访问受限 (HTTP {status_code})，尝试 Playwright 回退: {url}")
                
                if PLAYWRIGHT_AVAILABLE:
                    playwright_html = self._fetch_with_playwright(url)
                    if playwright_html and len(playwright_html) > 500:
                        # 使用Playwright获取的内容
                        soup = BeautifulSoup(playwright_html, 'html.parser')
                        for script in soup(["script", "style"]):
                            script.decompose()
                        text = soup.get_text(separator='\n', strip=True)
                        title = soup.title.string if soup.title else ""
                        logger.info(f"Playwright 回退成功: {url}")
                        return {'success': True, 'content': text, 'html': playwright_html, 'title': title}
                
                # Playwright也失败，记录并跳过
                logger.warning(f"页面访问受限，跳过重试: {url} (HTTP {status_code})")
                self.access_denied_urls.add(url)
                self.failed_urls.append({
                    'url': url,
                    'error': f'Access denied (HTTP {status_code})',
                    'timestamp': get_china_now()
                })
                return None
            
            # 智能检测：内容过短，可能是JS加载页面
            if result and result.get('success') and PLAYWRIGHT_AVAILABLE:
                html_content = result.get('html', '')
                if len(html_content) < 2048:
                    logger.info(f"智能检测: 内容过短 ({len(html_content)} bytes)，尝试 Playwright: {url}")
                    playwright_html = self._fetch_with_playwright(url)
                    if playwright_html and len(playwright_html) > len(html_content):
                        soup = BeautifulSoup(playwright_html, 'html.parser')
                        for script in soup(["script", "style"]):
                            script.decompose()
                        text = soup.get_text(separator='\n', strip=True)
                        title = soup.title.string if soup.title else ""
                        logger.info(f"Playwright 增强成功，内容长度从 {len(html_content)} 增加到 {len(playwright_html)}")
                        return {'success': True, 'content': text, 'html': playwright_html, 'title': title}
            
            # 其他错误才重试
            if result is None and retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.info(f"重试爬取 {url}，等待 {wait_time} 秒...")
                time.sleep(wait_time)
                return self._crawl_page_with_retry(url, retry_count + 1)
            
            if result is None:
                self.failed_urls.append({
                    'url': url,
                    'error': 'Max retries exceeded',
                    'timestamp': get_china_now()
                })
                logger.warning(f"爬取失败，已达最大重试次数: {url}")
            
            return result
            
        except Exception as e:
            logger.error(f"爬取异常 {url}: {str(e)}")
            
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.info(f"重试爬取 {url}，等待 {wait_time} 秒...")
                time.sleep(wait_time)
                return self._crawl_page_with_retry(url, retry_count + 1)
            else:
                self.failed_urls.append({
                    'url': url,
                    'error': str(e),
                    'timestamp': get_china_now()
                })
                return None
    
    def _extract_and_save_document(
        self,
        url: str,
        page_content: str,
        page_html: str,
        source_department: str
    ) -> Dict[str, bool]:
        """
        从页面内容中提取文档信息并保存到双知识库
        
        1. 默认知识库：存储完整内容
        2. 智能默认知识库：存储智能提取的正文内容
        
        内容对比逻辑：
        - 如果URL已存在，对比content_hash
        - 如果内容没变化，跳过更新（节省资源）
        - 如果内容有变化，更新文档并刷新last_update_date
        """
        try:
            # 提取标题
            soup = BeautifulSoup(page_html, 'html.parser')
            title = soup.title.string if soup.title else self._extract_title_from_content(page_content)
            
            # 提取发布时间
            publish_date = self._extract_publish_date(page_html)
            
            # 提取页面中的所有链接（用于存储到文档中）
            all_links = self._extract_all_links(page_html, url)
            
            # 智能提取正文内容
            from app.services.smart_content_extractor import SmartContentExtractor
            extractor = SmartContentExtractor()
            smart_result = extractor.extract(page_html, url)
            smart_content = smart_result.content if smart_result.content else page_content
            smart_title = smart_result.title if smart_result.title else title
            
            # 生成内容哈希
            content_hash = PolicyDocument.generate_content_hash(page_content)
            smart_content_hash = PolicyDocument.generate_content_hash(smart_content)
            
            result = {'created': False, 'updated': False, 'skipped': False}
            
            # ========== 保存到默认知识库（完整内容）==========
            existing_doc = self.kb_service.get_document_by_url(url)
            
            if existing_doc:
                # 对比内容哈希，判断内容是否变化
                if existing_doc.content_hash != content_hash:
                    # 内容有变化，更新文档
                    from app.schemas.policy_document import PolicyDocumentUpdate
                    self.kb_service.update_document(
                        existing_doc.id,
                        PolicyDocumentUpdate(
                            content=page_content,
                            content_hash=content_hash,
                            publish_date=publish_date,
                            external_links=all_links
                        )
                    )
                    logger.info(f"内容已更新(默认知识库): {url}")
                    result['updated'] = True
                elif existing_doc.external_links != all_links:
                    # 内容没变但链接变了，只更新链接
                    from app.schemas.policy_document import PolicyDocumentUpdate
                    self.kb_service.update_document(
                        existing_doc.id,
                        PolicyDocumentUpdate(external_links=all_links)
                    )
                    logger.debug(f"链接已更新(默认知识库): {url}")
                else:
                    # 内容和链接都没变化，跳过
                    logger.debug(f"内容无变化，跳过(默认知识库): {url}")
                    result['skipped'] = True
            else:
                doc_create = PolicyDocumentCreate(
                    title=title,
                    content=page_content,
                    source_url=url,
                    source_department=source_department,
                    source_type='crawler',
                    publish_date=publish_date,
                    knowledge_base_id='default',
                    external_links=all_links
                )
                
                self.kb_service.save_document(doc_create)
                logger.info(f"创建新文档(默认知识库): {url}" + (f", 发布时间: {publish_date}" if publish_date else ""))
                result['created'] = True
            
            # ========== 保存到智能默认知识库（智能提取的正文）==========
            smart_url = f"{url}#smart"  # 使用不同的URL标识
            existing_smart_doc = self.kb_service.get_document_by_url(smart_url)
            
            if existing_smart_doc:
                if existing_smart_doc.content_hash != smart_content_hash:
                    from app.schemas.policy_document import PolicyDocumentUpdate
                    self.kb_service.update_document(
                        existing_smart_doc.id,
                        PolicyDocumentUpdate(
                            title=smart_title,
                            content=smart_content,
                            content_hash=smart_content_hash,
                            publish_date=publish_date
                        )
                    )
                    logger.debug(f"内容已更新(智能知识库): {url}")
                else:
                    logger.debug(f"内容无变化，跳过(智能知识库): {url}")
            else:
                smart_doc_create = PolicyDocumentCreate(
                    title=smart_title,
                    content=smart_content,
                    source_url=smart_url,
                    source_department=source_department,
                    source_type='crawler',
                    publish_date=publish_date,
                    knowledge_base_id='smart_default'
                )
                
                self.kb_service.save_document(smart_doc_create)
                logger.debug(f"创建新文档(智能知识库): {url}, 正文长度: {len(smart_content)}")
            
            return result
                
        except Exception as e:
            logger.error(f"提取并保存文档失败 {url}: {str(e)}")
            return {'created': False, 'updated': False}
    
    def _extract_publish_date(self, html: str) -> Optional[datetime]:
        """
        从HTML中提取发布日期
        
        Args:
            html: HTML内容
            
        Returns:
            Optional[datetime]: 发布日期
        """
        import re
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 常见的日期选择器
            date_selectors = [
                # meta标签
                'meta[name="publishdate"]',
                'meta[name="publish_date"]',
                'meta[name="pubdate"]',
                'meta[property="article:published_time"]',
                'meta[property="og:published_time"]',
                'meta[name="DC.date"]',
                'meta[name="date"]',
                # 常见的日期class
                '.publish-date', '.pubdate', '.post-date', '.article-date',
                '.date', '.time', '.datetime', '.created-date',
                '.info-date', '.news-date', '.release-date',
                # 中文网站常见
                '.fabu_time', '.fb_time', '.publish_time', '.article_time',
                '.news_time', '.info_time', '.detail_time',
                # time标签
                'time[datetime]', 'time[pubdate]',
                # span/div with date
                'span.date', 'div.date', 'p.date',
            ]
            
            date_text = None
            
            # 尝试从选择器中提取日期
            for selector in date_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        if element.name == 'meta':
                            date_text = element.get('content', '')
                        elif element.name == 'time':
                            date_text = element.get('datetime', '') or element.get_text(strip=True)
                        else:
                            date_text = element.get_text(strip=True)
                        
                        if date_text:
                            break
                except:
                    continue
            
            # 如果选择器没找到，尝试从文本中提取
            if not date_text:
                # 常见的日期模式（包含时间部分）
                date_patterns = [
                    # 发布时间：2024-01-15 17:15:30 或 2024-01-15 17:15（优先匹配带时间的）
                    r'发布(?:时间|日期)[：:]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 发布时间：2024年1月15日 17:15
                    r'发布(?:时间|日期)[：:]\s*(\d{4}年\d{1,2}月\d{1,2}日\s*\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 时间：2024-01-15 17:15
                    r'时间[：:]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 日期：2024-01-15 17:15
                    r'日期[：:]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 2024-01-15 17:15:30 或 2024/01/15 17:15（独立的日期时间）
                    r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 2024年1月15日 17:15
                    r'(\d{4}年\d{1,2}月\d{1,2}日\s*\d{1,2}:\d{1,2}(?::\d{1,2})?)',
                    # 发布时间：2024-01-15（不带时间）
                    r'发布(?:时间|日期)[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
                    # 时间：2024-01-15（不带时间）
                    r'时间[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
                    # 日期：2024-01-15（不带时间）
                    r'日期[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
                    # 2024-01-15 或 2024/01/15（不带时间）
                    r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
                    # 2024年1月15日（不带时间）
                    r'(\d{4}年\d{1,2}月\d{1,2}日)',
                ]
                
                text = soup.get_text()
                for pattern in date_patterns:
                    match = re.search(pattern, text)
                    if match:
                        date_text = match.group(1)
                        break
            
            # 解析日期文本
            if date_text:
                return self._parse_date_text(date_text)
            
        except Exception as e:
            logger.debug(f"提取发布日期失败: {str(e)}")
        
        return None
    
    def _parse_date_text(self, date_text: str) -> Optional[datetime]:
        """
        解析日期文本为datetime对象
        
        Args:
            date_text: 日期文本
            
        Returns:
            Optional[datetime]: 解析后的日期
        """
        import re
        
        if not date_text:
            return None
        
        # 清理文本
        date_text = date_text.strip()
        
        # 尝试各种日期格式（优先匹配带时间的格式）
        date_formats = [
            # ISO格式
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S.%fZ',
            # 常见格式（带时间）
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d %H:%M',
            # 中文格式（带时间）
            '%Y年%m月%d日 %H:%M:%S',
            '%Y年%m月%d日 %H:%M',
            '%Y年%m月%d日%H:%M:%S',
            '%Y年%m月%d日%H:%M',
            # 不带时间的格式
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%Y年%m月%d日',
            '%Y年%m月%d',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_text, fmt)
            except ValueError:
                continue
        
        # 尝试用正则提取日期时间部分
        # 匹配 2024-01-15 17:15:30 或 2024-01-15 17:15 或 2024/01/15 17:15
        match = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', date_text)
        if match:
            try:
                year = int(match.group(1))
                month = int(match.group(2))
                day = int(match.group(3))
                hour = int(match.group(4))
                minute = int(match.group(5))
                second = int(match.group(6)) if match.group(6) else 0
                return datetime(year, month, day, hour, minute, second)
            except ValueError:
                pass
        
        # 匹配 2024年1月15日 17:15 或 2024年1月15日17:15
        match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日?\s*(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', date_text)
        if match:
            try:
                year = int(match.group(1))
                month = int(match.group(2))
                day = int(match.group(3))
                hour = int(match.group(4))
                minute = int(match.group(5))
                second = int(match.group(6)) if match.group(6) else 0
                return datetime(year, month, day, hour, minute, second)
            except ValueError:
                pass
        
        # 匹配只有日期的部分 2024-01-15 或 2024/01/15
        match = re.search(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', date_text)
        if match:
            try:
                year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
                return datetime(year, month, day)
            except ValueError:
                pass
        
        # 匹配 2024年1月15日
        match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日?', date_text)
        if match:
            try:
                year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
                return datetime(year, month, day)
            except ValueError:
                pass
        
        return None
    
    def _extract_title_from_content(self, content: str) -> str:
        """从内容中提取标题"""
        lines = content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 5:
                return line[:500]
        return "未命名文档"
    
    def _extract_all_links(self, html: str, base_url: str) -> List[str]:
        """
        从HTML中提取所有链接（用于存储到文档中）
        
        Args:
            html: HTML内容
            base_url: 基础URL
            
        Returns:
            List[str]: 所有链接列表（去重）
        """
        all_links = []
        seen_urls = set()
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                absolute_url = urljoin(base_url, href)
                
                # 验证URL格式
                if self._validate_url(absolute_url):
                    # 去重
                    if absolute_url not in seen_urls:
                        seen_urls.add(absolute_url)
                        # 获取链接文本作为描述
                        link_text = a_tag.get_text(strip=True)[:100] if a_tag.get_text(strip=True) else ""
                        all_links.append(absolute_url)
            
            logger.debug(f"从 {base_url} 提取了 {len(all_links)} 个链接")
            
        except Exception as e:
            logger.error(f"提取所有链接失败 {base_url}: {str(e)}")
        
        return all_links
    
    def _extract_links(self, html: str, base_url: str, include_external: bool = True) -> Dict[str, List[str]]:
        """
        从HTML中提取链接（支持同组织域名、IP地址和外部链接）
        
        Args:
            html: HTML内容
            base_url: 基础URL
            include_external: 是否包含外部链接
            
        Returns:
            Dict: {'internal': [...], 'external': [...]}
        """
        internal_links = []
        external_links = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            base_domain = urlparse(base_url).netloc
            base_org_domain = self._get_org_domain(base_domain)
            
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                absolute_url = urljoin(base_url, href)
                
                if self._validate_url(absolute_url):
                    link_domain = urlparse(absolute_url).netloc
                    
                    # 检查是否是IP地址 - 视为内部链接
                    if self._is_ip_address(link_domain):
                        internal_links.append(absolute_url)
                        continue
                    
                    # 检查是否属于同一组织（hbu.cn 和 hbu.edu.cn 视为同一组织）
                    link_org_domain = self._get_org_domain(link_domain)
                    if link_org_domain == base_org_domain:
                        internal_links.append(absolute_url)
                    elif include_external:
                        # 外部链接
                        external_links.append(absolute_url)
            
            logger.info(f"从 {base_url} 提取了 {len(internal_links)} 个内部链接, {len(external_links)} 个外部链接")
            
        except Exception as e:
            logger.error(f"提取链接失败 {base_url}: {str(e)}")
        
        return {'internal': internal_links, 'external': external_links}
    
    def _is_ip_address(self, domain: str) -> bool:
        """
        检查是否是IP地址（包括带端口的情况）
        
        例如：
        - 202.206.1.231 -> True
        - 10.188.255.2:6080 -> True
        - hbu.cn -> False
        """
        import re
        # 移除端口号
        host = domain.split(':')[0]
        # 检查是否是IPv4地址
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        return bool(re.match(ip_pattern, host))
    
    def _get_org_domain(self, domain: str) -> str:
        """
        提取组织域名（用于判断是否属于同一组织）
        
        例如：
        - itc.hbu.cn -> hbu
        - hbu.edu.cn -> hbu
        - wx.s.hbu.cn -> hbu
        - mail.hbu.edu.cn -> hbu
        - www.example.com -> example
        
        这样 hbu.cn 和 hbu.edu.cn 会被视为同一组织
        """
        if not domain:
            return ""
        
        parts = domain.lower().split('.')
        
        # 处理特殊的二级域名（如 .edu.cn, .com.cn, .org.cn 等）
        special_second_level = {'edu', 'com', 'org', 'net', 'gov', 'ac'}
        
        if len(parts) >= 3:
            # 检查是否是特殊的二级域名
            if parts[-2] in special_second_level and parts[-1] == 'cn':
                # 如 hbu.edu.cn -> hbu, mail.hbu.edu.cn -> hbu
                return parts[-3]
            else:
                # 如 itc.hbu.cn -> hbu
                return parts[-2]
        elif len(parts) == 2:
            # 如 hbu.cn -> hbu
            return parts[0]
        else:
            return domain
    
    def _validate_url(self, url: str) -> bool:
        """验证URL格式"""
        try:
            result = urlparse(url)
            return all([
                result.scheme in ['http', 'https'],
                result.netloc,
                result.netloc.strip()
            ])
        except Exception:
            return False
    
    def get_failed_urls(self) -> List[Dict[str, Any]]:
        """获取失败的URL列表"""
        return self.failed_urls.copy()
    
    def clear_failed_urls(self) -> None:
        """清空失败URL队列"""
        self.failed_urls.clear()
