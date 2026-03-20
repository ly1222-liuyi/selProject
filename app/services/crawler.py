"""
爬虫服务
需求: 1.1, 1.2, 1.3, 1.5, 1.6

使用Crawl4AI进行网页内容抓取
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import urlparse, urljoin
import hashlib

from crawl4ai import AsyncWebCrawler
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from crawl4ai.chunking_strategy import RegexChunking

from app.models.crawler_task import CrawlerTask, CrawlRule
from app.models.policy_document import PolicyDocument
from app.schemas.policy_document import PolicyDocumentCreate, PolicyDocumentUpdate
from app.services.knowledge_base import KnowledgeBaseService
from app.services.smart_content_extractor import SmartContentExtractor


logger = logging.getLogger(__name__)


class CrawlerError(Exception):
    """爬虫错误基类"""
    pass


class NetworkError(CrawlerError):
    """网络错误"""
    pass


class ParseError(CrawlerError):
    """解析错误"""
    pass


class CrawlerService:
    """
    爬虫服务
    负责执行网页爬取任务，提取内容并存储到知识库
    """
    
    def __init__(self, kb_service: KnowledgeBaseService, max_retries: int = 3):
        """
        初始化爬虫服务
        
        Args:
            kb_service: 知识库服务实例
            max_retries: 最大重试次数
        """
        self.kb_service = kb_service
        self.crawler = None
        self.max_retries = max_retries
        self.failed_urls = []  # 失败URL队列
        
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.crawler = AsyncWebCrawler(verbose=True)
        await self.crawler.__aenter__()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.crawler:
            await self.crawler.__aexit__(exc_type, exc_val, exc_tb)
    
    async def execute_crawl_task(
        self,
        task: CrawlerTask,
        max_pages: int = 100,
        seed_urls: Optional[List[str]] = None,
        source_type: str = 'crawler',
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        执行爬取任务
        
        Args:
            task: 爬虫任务对象
            max_pages: 最大爬取页面数
            seed_urls: 初始URL列表（可选，如果提供则忽略task.target_url）
            progress_callback: 进度回调函数 async def callback(stats: dict)
            
        Returns:
            Dict: 执行结果统计
            {
                'success': bool,
                'pages_crawled': int,
                'documents_created': int,
                'documents_updated': int,
                'errors': List[str]
            }
        """
        logger.info(f"开始执行爬取任务: {task.name}")
        
        result = {
            'success': True,
            'pages_crawled': 0,
            'documents_created': 0,
            'documents_updated': 0,
            'errors': []
        }
        
        try:
            # 解析爬取规则
            crawl_rules = [
                CrawlRule.from_dict(rule) if isinstance(rule, dict) else rule
                for rule in task.crawl_rules
            ]
            
            # 检查是否需要跟随链接
            follow_links = any(rule.follow_links for rule in crawl_rules)
            max_depth = max((rule.max_depth for rule in crawl_rules if rule.follow_links), default=1)
            
            # 爬取起始URL
            urls_to_crawl = []
            if seed_urls and len(seed_urls) > 0:
                # 使用提供的种子URL
                for url in seed_urls:
                    if url and url.strip():
                        urls_to_crawl.append((url.strip(), 0))
            elif task.target_url and task.target_url.strip():
                # 使用任务的目标URL
                urls_to_crawl.append((task.target_url.strip(), 0))
            else:
                logger.warning(f"任务 {task.name} 没有目标URL也没有种子URL")
            
            crawled_urls = set()
            
            while urls_to_crawl and (max_pages <= 0 or result['pages_crawled'] < max_pages):
                url, depth = urls_to_crawl.pop(0)
                
                # 检查是否已爬取
                if url in crawled_urls:
                    continue
                
                # 检查深度限制
                if depth > max_depth:
                    logger.info(f"跳过URL（超过最大深度{max_depth}）: {url}")
                    continue
                    
                try:
                    # 爬取页面（带重试）
                    page_result = await self._crawl_page_with_retry(url, crawl_rules)
                    
                    if page_result:
                        crawled_urls.add(url)
                        result['pages_crawled'] += 1
                        
                        # 提取并保存文档
                        doc_result = await self._extract_and_save_document(
                            url=url,
                            page_content=page_result['content'],
                            page_html=page_result.get('html', ''),
                            source_department=task.name,
                            source_type=source_type
                        )
                        
                        if doc_result['created']:
                            result['documents_created'] += 1
                        elif doc_result['updated']:
                            result['documents_updated'] += 1
                        
                        # 提取链接（如果规则允许且未达到最大深度）
                        if follow_links and depth < max_depth:
                            new_urls = self._extract_links(
                                page_result.get('html', ''),
                                base_url=url
                            )
                            
                            # 添加新URL到队列（深度+1）
                            for new_url in new_urls:
                                if new_url not in crawled_urls:
                                    urls_to_crawl.append((new_url, depth + 1))
                            
                            logger.info(
                                f"从 {url} 发现 {len(new_urls)} 个新链接, "
                                f"当前深度: {depth}, 队列中待爬取: {len(urls_to_crawl)}"
                            )
                        
                        # 调用进度回调
                        if progress_callback:
                            try:
                                await progress_callback(result)
                            except Exception as e:
                                logger.error(f"进度回调执行失败: {e}")
                    
                except Exception as e:
                    error_msg = f"爬取页面失败 {url}: {str(e)}"
                    logger.error(error_msg)
                    result['errors'].append(error_msg)
                    
                # 限流：每次请求后等待
                await asyncio.sleep(1)
            
            # 检查是否因为达到最大页面数而停止
            if urls_to_crawl and max_pages > 0 and result['pages_crawled'] >= max_pages:
                logger.warning(
                    f"达到最大爬取页面数 {max_pages}, "
                    f"还有 {len(urls_to_crawl)} 个URL未爬取"
                )
            
            logger.info(
                f"爬取任务完成: {task.name}, "
                f"爬取页面: {result['pages_crawled']}, "
                f"新建文档: {result['documents_created']}, "
                f"更新文档: {result['documents_updated']}, "
                f"已爬取URL总数: {len(crawled_urls)}"
            )
            
        except Exception as e:
            error_msg = f"执行爬取任务失败: {str(e)}"
            logger.error(error_msg)
            result['success'] = False
            result['errors'].append(error_msg)
        
        return result
    
    async def _crawl_page(
        self,
        url: str,
        crawl_rules: List[CrawlRule],
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """
        爬取单个页面
        
        Args:
            url: 页面URL
            crawl_rules: 爬取规则列表
            **kwargs: 传递给 crawler.arun 的额外参数
            
        Returns:
            Dict: 页面内容
            {
                'content': str,  # 提取的文本内容
                'html': str,     # 原始HTML
                'metadata': dict # 元数据
            }
        """
        try:
            # 使用Crawl4AI爬取页面
            # 支持 magic 模式和其他参数
            result = await self.crawler.arun(url=url, **kwargs)
            
            if not result.success:
                logger.warning(f"爬取失败: {url}")
                return None
            
            return {
                'content': self._fix_encoding(result.markdown or result.cleaned_html or ''),
                'html': self._fix_encoding(result.html),
                'metadata': {
                    'url': url,
                    'title': self._fix_encoding(result.metadata.get('title', '')),
                    'description': self._fix_encoding(result.metadata.get('description', '')),
                }
            }
            
        except Exception as e:
            logger.error(f"爬取页面异常 {url}: {str(e)}")
            return None
            
    def _fix_encoding(self, text: str) -> str:
        """
        尝试修复乱码 (Windows-1252 -> UTF-8)
        当UTF-8响应被错误识别为Latin-1/CP1252时会出现这种情况
        
        Args:
            text: 可能乱码的文本
            
        Returns:
            str: 修复后的文本
        """
        if not text:
            return text
            
        try:
            # 尝试回退编码 - 常见的是将UTF-8误识别为CP1252或Latin-1
            # 1. 尝试 CP1252 -> UTF-8
            try:
                fixed = text.encode('cp1252').decode('utf-8')
                # 启发式检查：修复后长度变短且包含非ASCII字符
                if len(fixed) < len(text) and any(ord(c) > 127 for c in fixed):
                    return fixed
            except Exception:
                pass

            # 2. 尝试 ISO-8859-1 -> UTF-8
            try:
                fixed = text.encode('iso-8859-1').decode('utf-8')
                if len(fixed) < len(text) and any(ord(c) > 127 for c in fixed):
                    return fixed
            except Exception:
                pass
            
            return text
        except Exception:
            # 转换失败，说明不是这种类型的乱码，返回原文本
            return text
    
    async def _crawl_page_with_retry(
        self,
        url: str,
        crawl_rules: List[CrawlRule],
        retry_count: int = 0
    ) -> Optional[Dict[str, Any]]:
        """
        带重试的爬取页面，支持智能回退和反爬绕过
        
        策略：
        1. 默认尝试标准爬取
        2. 如果内容过短(<1000字节)或失败，尝试：
           - 启用 magic 模式 (auto_wait, js_code)
           - 切换移动端 User-Agent
           - 增加等待时间
        
        Args:
            url: 页面URL
            crawl_rules: 爬取规则列表
            retry_count: 当前重试次数
            
        Returns:
            Optional[Dict]: 页面内容，失败返回None
        """
        try:
            # 根据重试次数决定策略
            run_kwargs = {}
            if retry_count > 0:
                logger.info(f"第 {retry_count} 次重试: {url}")
                
                # 重试策略 1: 启用 magic 模式 (如果 crawler 支持)
                # 或增加等待时间
                run_kwargs['magic'] = True
                
                # 重试策略 2: 切换移动端 User-Agent (模拟手机访问)
                if retry_count >= 2:
                    run_kwargs['user_agent'] = 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1'
                    run_kwargs['viewport'] = {'width': 375, 'height': 812}
                    logger.info(f"切换移动端 UA 重试: {url}")
                
            # 执行爬取
            result = await self._crawl_page(url, crawl_rules, **run_kwargs)
            
            # 智能检测结果质量
            is_valid = False
            if result:
                content_len = len(result.get('content', ''))
                # 如果内容长度正常，或者是最后一次重试，则认为有效
                if content_len > 1000 or retry_count >= self.max_retries:
                    is_valid = True
                else:
                    logger.warning(f"爬取内容过短 ({content_len} bytes)，可能是反爬或JS未加载: {url}")
            
            if is_valid:
                return result
            
            # 如果无效且还有重试机会，继续重试
            if retry_count < self.max_retries:
                # 指数退避，但对于短内容重试可以快一点
                wait_time = 2 ** retry_count
                logger.info(f"等待 {wait_time} 秒后重试...")
                await asyncio.sleep(wait_time)
                return await self._crawl_page_with_retry(url, crawl_rules, retry_count + 1)
            
            # 最终失败
            if result is None:
                # 只有完全没拿到结果才记录为失败
                self.failed_urls.append({
                    'url': url,
                    'error': 'Max retries exceeded or content too short',
                    'timestamp': datetime.utcnow()
                })
                logger.error(f"爬取失败，已达最大重试次数: {url}")
            else:
                # 虽然内容短但还是返回结果（尽量保留）
                logger.warning(f"达到最大重试次数，返回较短内容: {url}")
                return result
            
            return None
            
        except Exception as e:
            logger.error(f"爬取异常 {url}: {str(e)}")
            
            if retry_count < self.max_retries:
                wait_time = 2 ** retry_count
                logger.info(f"重试爬取 {url}，等待 {wait_time} 秒...")
                await asyncio.sleep(wait_time)
                return await self._crawl_page_with_retry(url, crawl_rules, retry_count + 1)
            else:
                # 加入失败队列
                self.failed_urls.append({
                    'url': url,
                    'error': str(e),
                    'timestamp': datetime.utcnow()
                })
                return None
    
    async def _extract_and_save_document(
        self,
        url: str,
        page_content: str,
        page_html: str,
        source_department: str,
        source_type: str = 'crawler'
    ) -> Dict[str, bool]:
        """
        从页面内容中提取文档信息并保存到双知识库
        
        1. 默认知识库：存储完整内容
        2. 智能默认知识库：存储智能提取的正文内容
        
        Args:
            url: 页面URL
            page_content: 页面文本内容
            page_html: 页面HTML
            source_department: 来源部门
            
        Returns:
            Dict: {'created': bool, 'updated': bool}
        """
        try:
            # 提取标题
            title = self._extract_title(page_html, page_content)
            
            # 提取发布日期
            publish_date = self._extract_publish_date(page_html)
            
            # 提取页面中的所有链接
            all_links = self._extract_links(page_html, url)
            
            # 智能提取正文内容
            extractor = SmartContentExtractor()
            smart_result = extractor.extract(page_html, url)
            smart_content = smart_result.content if smart_result.content else page_content
            smart_title = smart_result.title if smart_result.title else title
            
            # 生成内容哈希
            content_hash = PolicyDocument.generate_content_hash(page_content)
            smart_content_hash = PolicyDocument.generate_content_hash(smart_content)
            
            result = {'created': False, 'updated': False}
            
            # ========== 1. 保存到默认知识库（完整内容）==========
            existing_doc = self.kb_service.get_document_by_url(url)
            
            if existing_doc:
                # 检查内容是否变化
                if existing_doc.content_hash != content_hash:
                    # 检查新标题是否有效
                    # 如果原有标题看起来是好的（比如来自搜索结果），而新标题是乱码或空的，保留原标题
                    final_title = title
                    if existing_doc.title and len(existing_doc.title) > 5 and (not title or len(title) < 2 or 'ae' in title):
                        # 简单启发式：如果新标题包含典型乱码特征 'ae' (如 ae²³) 且原标题正常，则保留原标题
                         final_title = existing_doc.title

                    # 内容已更新，更新文档
                    self.kb_service.update_document(
                        existing_doc.id,
                        PolicyDocumentUpdate(
                            title=final_title,
                            content=page_content,
                            content_hash=content_hash,
                            publish_date=publish_date,
                            external_links=all_links
                        )
                    )
                    logger.info(f"更新文档(默认知识库): {url}")
                    result['updated'] = True
                elif existing_doc.external_links != all_links:
                    # 内容没变但链接变了，只更新链接
                    self.kb_service.update_document(
                        existing_doc.id,
                        PolicyDocumentUpdate(external_links=all_links)
                    )
            else:
                # 创建新文档
                doc_create = PolicyDocumentCreate(
                    title=title,
                    content=page_content,
                    source_url=url,
                    source_department=source_department,
                    source_type=source_type,
                    publish_date=publish_date,
                    knowledge_base_id='default',
                    external_links=all_links
                )
                
                self.kb_service.save_document(doc_create)
                logger.info(f"创建新文档(默认知识库): {url}")
                result['created'] = True

            # ========== 2. 保存到智能默认知识库（智能提取的正文）==========
            smart_url = f"{url}#smart"  # 使用不同的URL标识
            existing_smart_doc = self.kb_service.get_document_by_url(smart_url)
            
            if existing_smart_doc:
                if existing_smart_doc.content_hash != smart_content_hash:
                    self.kb_service.update_document(
                        existing_smart_doc.id,
                        PolicyDocumentUpdate(
                            title=smart_title,
                            content=smart_content,
                            content_hash=smart_content_hash,
                            publish_date=publish_date
                        )
                    )
                    logger.debug(f"更新文档(智能知识库): {url}")
            else:
                smart_doc_create = PolicyDocumentCreate(
                    title=smart_title,
                    content=smart_content,
                    source_url=smart_url,
                    source_department=source_department,
                    source_type=source_type,
                    publish_date=publish_date,
                    knowledge_base_id='smart_default'
                )
                
                self.kb_service.save_document(smart_doc_create)
                logger.debug(f"创建新文档(智能知识库): {url}")
                
            return result
                
        except Exception as e:
            logger.error(f"提取并保存文档失败 {url}: {str(e)}")
            return {'created': False, 'updated': False}
    
    def _extract_title(self, html: str, content: str) -> str:
        """
        从HTML或内容中提取标题
        
        Args:
            html: HTML内容
            content: 文本内容
            
        Returns:
            str: 标题
        """
        # 简单实现：从内容的第一行提取
        lines = content.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 5:
                return line[:500]  # 限制长度
        
        return "未命名文档"
    
    def _extract_publish_date(self, html: str) -> Optional[datetime]:
        """
        从HTML中提取发布日期
        
        Args:
            html: HTML内容
            
        Returns:
            Optional[datetime]: 发布日期
        """
        import re
        from bs4 import BeautifulSoup
        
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
                # 常见的日期模式
                date_patterns = [
                    # 2024-01-15 或 2024/01/15
                    r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
                    # 2024年1月15日
                    r'(\d{4}年\d{1,2}月\d{1,2}日)',
                    # 发布时间：2024-01-15
                    r'发布(?:时间|日期)[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
                    # 时间：2024-01-15
                    r'时间[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
                    # 日期：2024-01-15
                    r'日期[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?)',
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
        from datetime import datetime
        
        if not date_text:
            return None
        
        # 清理文本
        date_text = date_text.strip()
        
        # 尝试各种日期格式
        date_formats = [
            # ISO格式
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S.%fZ',
            '%Y-%m-%dT%H:%M:%S%z',
            # 常见格式
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d %H:%M',
            '%Y/%m/%d',
            # 中文格式
            '%Y年%m月%d日 %H:%M:%S',
            '%Y年%m月%d日 %H:%M',
            '%Y年%m月%d日',
            '%Y年%m月%d',
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_text, fmt)
            except ValueError:
                continue
        
        # 尝试提取日期部分
        # 匹配 2024-01-15 或 2024/01/15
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
    
    def _extract_links(self, html: str, base_url: str) -> List[str]:
        """
        从HTML中提取链接
        
        Args:
            html: HTML内容
            base_url: 基础URL
            
        Returns:
            List[str]: 链接列表
        """
        from bs4 import BeautifulSoup
        
        links = []
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 提取所有<a>标签的href
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                
                # 转换为绝对URL
                absolute_url = urljoin(base_url, href)
                
                # 验证URL
                if self.validate_url(absolute_url):
                    # 确保是同一域名（避免爬取外部网站）
                    base_domain = urlparse(base_url).netloc
                    link_domain = urlparse(absolute_url).netloc
                    
                    if base_domain == link_domain:
                        links.append(absolute_url)
            
            logger.info(f"从 {base_url} 提取了 {len(links)} 个链接")
            
        except Exception as e:
            logger.error(f"提取链接失败 {base_url}: {str(e)}")
        
        return links
    
    def get_failed_urls(self) -> List[Dict[str, Any]]:
        """
        获取失败的URL列表
        
        Returns:
            List[Dict]: 失败URL信息列表
        """
        return self.failed_urls.copy()
    
    def clear_failed_urls(self) -> None:
        """清空失败URL队列"""
        self.failed_urls.clear()
    
    def validate_url(self, url: str) -> bool:
        """
        验证URL格式
        
        Args:
            url: URL字符串
            
        Returns:
            bool: 是否有效
        """
        try:
            result = urlparse(url)
            # 只接受http和https协议，且netloc不为空
            return all([
                result.scheme in ['http', 'https'],
                result.netloc,
                result.netloc.strip()  # 确保不只是空格
            ])
        except Exception:
            return False
    
    def validate_cron_expression(self, cron_expr: str) -> bool:
        """
        验证cron表达式
        
        Args:
            cron_expr: cron表达式
            
        Returns:
            bool: 是否有效
        """
        # 简单验证：检查是否有5个或6个字段
        if not cron_expr:
            return False
        
        parts = cron_expr.strip().split()
        return len(parts) in [5, 6]
    
    def validate_crawl_rules(self, crawl_rules: List[Dict[str, Any]]) -> bool:
        """
        验证爬取规则完整性
        
        Args:
            crawl_rules: 爬取规则列表
            
        Returns:
            bool: 是否有效
        """
        if not crawl_rules:
            return False
        
        for rule in crawl_rules:
            # 检查必需字段
            if 'selector' not in rule or 'extract_fields' not in rule:
                return False
            
            # 检查字段类型
            if not isinstance(rule['selector'], str):
                return False
            
            # 检查selector不为空
            if not rule['selector'] or not rule['selector'].strip():
                return False
            
            if not isinstance(rule['extract_fields'], list):
                return False
            
            if not rule['extract_fields']:
                return False
        
        return True
