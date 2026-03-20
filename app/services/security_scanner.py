"""
网站安全扫描服务
功能：
1. 使用site:搜索操作符进行全站检索
2. 检测外链安全性（非法外链）
3. 检测敏感信息泄露
4. 检测错误信息和异常内容
"""

import logging
import re
import asyncio
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse, urljoin
from datetime import datetime
import httpx
import random
from sqlalchemy.orm import Session

# 尝试导入 playwright
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
    logging.info("DEBUG: Playwright module imported successfully.")
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logging.warning("DEBUG: Playwright module NOT found.")

from app.services.web_search import WebSearchService, WebSearchResult
from app.services.llm_client import get_llm_client, Message, LLMClient
from app.config import settings


logger = logging.getLogger(__name__)

# 添加临时调试日志文件
try:
    debug_handler = logging.FileHandler('debug_scanner.log', encoding='utf-8')
    debug_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(debug_handler)
    logger.setLevel(logging.DEBUG)
except Exception:
    pass


# 敏感信息模式
SENSITIVE_PATTERNS = {
    'phone': {
        'pattern': r'1[3-9]\d{9}',
        'description': '手机号码',
        'severity': 'medium'
    },
    'id_card': {
        'pattern': r'\d{17}[\dXx]',
        'description': '身份证号',
        'severity': 'high'
    },
    'email': {
        'pattern': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        'description': '电子邮箱',
        'severity': 'low'
    },
    'bank_card': {
        'pattern': r'\d{16,19}',
        'description': '银行卡号',
        'severity': 'high'
    },
    'api_key': {
        'pattern': r'(?:api[_-]?key|apikey|access[_-]?token)["\s:=]+["\']?([a-zA-Z0-9_-]{20,})',
        'description': 'API密钥',
        'severity': 'critical'
    },
    'password': {
        'pattern': r'(?:password|passwd|pwd)["\s:=]+["\']?([^\s"\']{6,})',
        'description': '密码泄露',
        'severity': 'critical'
    },
    'internal_ip': {
        'pattern': r'(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})',
        'description': '内网IP地址',
        'severity': 'medium'
    }
}

# 可疑外链域名模式
SUSPICIOUS_DOMAINS = [
    r'.*\.tk$',
    r'.*\.ml$',
    r'.*\.ga$',
    r'.*\.cf$',
    r'.*\.gq$',
    r'.*bit\.ly.*',
    r'.*tinyurl\.com.*',
    r'.*t\.co.*',
    r'.*goo\.gl.*',
]

# 非法/敏感关键词
ILLEGAL_KEYWORDS = [
    '赌博', '博彩', '六合彩', '时时彩', '彩票预测',
    '色情', '成人', 'xxx', 'porn',
    '代孕', '代开发票', '假证',
    '黑客', '破解', '外挂', '作弊',
    '传销', '庞氏骗局',
]

# 错误信息模式
ERROR_PATTERNS = [
    r'(?:error|exception|fatal|warning)[\s:]+',
    r'(?:stack\s*trace|traceback)',
    r'(?:sql\s*syntax|mysql|postgresql|oracle)\s*error',
    r'(?:undefined\s*variable|undefined\s*index)',
    r'(?:access\s*denied|permission\s*denied)',
    r'(?:404\s*not\s*found|500\s*internal)',
    r'(?:404\s*not\s*found|500\s*internal)',
]

# 常见User-Agents
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]


class SecurityIssue:
    """安全问题"""
    
    def __init__(
        self,
        issue_type: str,
        severity: str,
        title: str,
        description: str,
        url: str,
        evidence: Optional[str] = None,
        recommendation: Optional[str] = None
    ):
        self.issue_type = issue_type
        self.severity = severity  # critical, high, medium, low, info
        self.title = title
        self.description = description
        self.url = url
        self.evidence = evidence
        self.recommendation = recommendation
        self.detected_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'issue_type': self.issue_type,
            'severity': self.severity,
            'title': self.title,
            'description': self.description,
            'url': self.url,
            'evidence': self.evidence,
            'recommendation': self.recommendation,
            'detected_at': self.detected_at.isoformat()
        }


class SecurityScanResult:
    """安全扫描结果"""
    
    def __init__(self, target_domain: str):
        self.target_domain = target_domain
        self.scan_start = datetime.now()
        self.scan_end: Optional[datetime] = None
        self.pages_scanned = 0
        self.issues: List[SecurityIssue] = []
        self.external_links: List[Dict[str, Any]] = []
        self.search_results: List[Dict[str, Any]] = []
        self.status = 'running'
        self.error: Optional[str] = None
    
    def add_issue(self, issue: SecurityIssue):
        self.issues.append(issue)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'target_domain': self.target_domain,
            'scan_start': self.scan_start.isoformat(),
            'scan_end': self.scan_end.isoformat() if self.scan_end else None,
            'pages_scanned': self.pages_scanned,
            'issues': [i.to_dict() for i in self.issues],
            'issues_summary': self._get_issues_summary(),
            'external_links': self.external_links,
            'search_results': self.search_results,
            'status': self.status,
            'error': self.error
        }
    
    def _get_issues_summary(self) -> Dict[str, int]:
        summary = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'info': 0}
        for issue in self.issues:
            if issue.severity in summary:
                summary[issue.severity] += 1
        return summary


class SecurityScanner:
    """网站安全扫描器"""
    
    
    def __init__(self):
        # Initialize with default, but will be re-configured in scan_site if db is provided
        self.web_search = WebSearchService()
        self.http_client = httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )
    
    def _get_random_headers(self) -> Dict[str, str]:
        """获取随机请求头"""
        return {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1'
        }

    def _fetch_with_playwright(self, url: str, is_mobile: bool = False) -> Optional[str]:
        """
        使用Playwright同步API获取页面内容（抗反爬）
        :param url: 目标URL
        :param is_mobile: 是否模拟移动端设备
        """
        if not PLAYWRIGHT_AVAILABLE:
            return None
            
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                
                # 配置上下文
                if is_mobile:
                    # 模拟 iPhone 12 Pro
                    viewport = {'width': 390, 'height': 844}
                    user_agent = "Mozilla/5.0 (iPhone; CPU iPhone OS 14_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Mobile/15E148 Safari/604.1"
                    logger.info(f"使用移动端指纹爬取: {url}")
                else:
                    viewport = {'width': 1920, 'height': 1080}
                    user_agent = random.choice(USER_AGENTS)

                context = browser.new_context(
                   viewport=viewport,
                   user_agent=user_agent,
                   is_mobile=is_mobile,
                   has_touch=is_mobile
                )
                page = context.new_page()
                
                # 尝试多种加载策略，处理超时回退
                page_loaded = False
                
                # 策略1: 使用 domcontentloaded (最可靠)
                try:
                    logger.info(f"Playwright 策略1: domcontentloaded - {url}")
                    page.goto(url, timeout=30000, wait_until='domcontentloaded')
                    page_loaded = True
                except Exception as e1:
                    logger.warning(f"domcontentloaded 超时: {e1}")
                    # 策略2: 如果超时，尝试 commit (最快)
                    try:
                        logger.info(f"Playwright 策略2: commit - {url}")
                        page.goto(url, timeout=15000, wait_until='commit')
                        page_loaded = True
                    except Exception as e2:
                        logger.warning(f"commit 也超时: {e2}")
                        # 如果页面已部分加载，尝试获取当前内容
                        try:
                            current_content = page.content()
                            if current_content and len(current_content) > 500:
                                page_loaded = True
                                logger.info(f"使用部分加载的内容: {len(current_content)} bytes")
                        except:
                            pass
                
                if not page_loaded:
                    browser.close()
                    return None
                
                # 等待 JS 执行
                try:
                    page.wait_for_timeout(3000)
                except:
                    pass
                
                # 尝试滚动页面以触发懒加载
                try:
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    page.wait_for_timeout(1000)
                except:
                    pass
                
                # 策略1: 获取所有 Frame 的内容 (Iframe穿透)
                full_content = []
                # 主 Frame 内容
                main_content = page.content()
                full_content.append(main_content)
                
                # 遍历所有子 Frame
                for frame in page.frames:
                    try:
                        if frame != page.main_frame:
                            # 尝试等待 Frame 加载
                            frame.wait_for_load_state('domcontentloaded', timeout=2000)
                            frame_content = frame.content()
                            if frame_content:
                                full_content.append(f"<!-- FRAME START: {frame.url} -->\n{frame_content}\n<!-- FRAME END -->")
                    except Exception as e:
                        logger.debug(f"Frame extract failed: {e}")
                        continue
                
                # 合并内容
                final_content = "\n".join(full_content)
                
                logger.info(f"Playwright 成功获取内容: {len(final_content)} bytes from {url}")
                browser.close()
                return final_content
        except Exception as e:
            logger.error(f"Playwright fetch failed for {url}: {e}")
            return None
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.http_client.aclose()
    
    async def _discover_subdomains(self, domain: str) -> List[str]:
        """
        发现子域名
        通过爬取主页和常见子域名前缀来发现子域名
        """
        subdomains = set()
        subdomains.add(domain)  # 添加主域名
        subdomains.add(f"www.{domain}")  # 添加www子域名
        
        # 常见的子域名前缀（针对教育机构）
        common_prefixes = [
            'www', 'mail', 'oa', 'vpn', 'lib', 'library',
            'news', 'info', 'portal', 'home', 'web',
            'cxcy', 'itc', 'jwc', 'xgb', 'kyc', 'rsc',
            'nic', 'net', 'ftp', 'download', 'file',
            'bbs', 'forum', 'blog', 'wiki',
            'api', 'app', 'mobile', 'm',
            'admin', 'manage', 'cms',
            'student', 'teacher', 'staff',
            'graduate', 'undergraduate',
            'research', 'lab', 'labs',
            'dept', 'college', 'school',
            'finance', 'hr', 'it',
        ]
        
        # 尝试爬取主页获取更多子域名
        try:
            for scheme in ['https', 'http']:
                try:
                    url = f"{scheme}://{domain}"
                    response = await self.http_client.get(url, timeout=10.0)
                    if response.status_code == 200:
                        content = response.text
                        # 提取所有链接中的子域名
                        import re
                        # 匹配 href 中的子域名
                        links = re.findall(r'href=["\']https?://([^/"\']+)', content, re.IGNORECASE)
                        for link_domain in links:
                            link_domain = link_domain.lower()
                            if link_domain.endswith('.' + domain.lower()) or link_domain == domain.lower():
                                subdomains.add(link_domain)
                        break
                except Exception as e:
                    logger.debug(f"爬取 {scheme}://{domain} 失败: {e}")
                    continue
        except Exception as e:
            logger.warning(f"发现子域名时出错: {e}")
        
        # 检测常见子域名是否存在
        for prefix in common_prefixes[:15]:  # 只检测前15个常见前缀，避免太慢
            subdomain = f"{prefix}.{domain}"
            if subdomain not in subdomains:
                try:
                    # 快速检测子域名是否存在
                    response = await self.http_client.head(
                        f"https://{subdomain}",
                        timeout=3.0,
                        follow_redirects=False
                    )
                    if response.status_code < 500:
                        subdomains.add(subdomain)
                        logger.info(f"发现子域名: {subdomain}")
                except Exception:
                    pass
        
        return list(subdomains)
    
    async def scan_site(
        self,
        domain: str,
        max_pages: int = 50,
        check_external_links: bool = True,
        check_sensitive_info: bool = True,
        check_illegal_content: bool = True,
        check_errors: bool = True,
        include_subdomains: bool = False,
        enhanced_mode: bool = False,
        db: Optional[Session] = None,
        progress_callback: Optional[callable] = None,
        should_stop: Optional[callable] = None
    ) -> SecurityScanResult:
        '''
        执行网站安全扫描
        
        Args:
            domain: 目标域名
            max_pages: 最大扫描页面数
            check_external_links: 是否检查外链
            check_sensitive_info: 是否检查敏感信息
            check_illegal_content: 是否检查非法内容
            check_errors: 是否检查错误信息
            include_subdomains: 是否包含子域名扫描
            
        Returns:
            SecurityScanResult: 扫描结果
        '''
        result = SecurityScanResult(domain)
        
        try:
            # 处理 site: 前缀
            logger.info(f"DEBUG: scan_site called for {domain} with max_pages={max_pages}")
            logger.info(f"DEBUG: PLAYWRIGHT_AVAILABLE = {PLAYWRIGHT_AVAILABLE}")
            
            target_domain = domain
            if domain.lower().startswith('site:'):
                target_domain = domain[5:].strip()
            
            # 配置 WebSearchService
            if db:
                from app.models.system_config import SystemConfig
                from app.core.config import settings
                
                # 从数据库读取配置
                config_items = db.query(SystemConfig).filter(SystemConfig.category == 'search').all()
                search_config = {item.key: item.value for item in config_items}
                
                provider = search_config.get('provider', settings.web_search_provider)
                searxng_url = search_config.get('searxng_url', settings.searxng_base_url)
                tavily_key = search_config.get('tavily_key', settings.tavily_api_key)
                
                # Re-configure WebSearchService
                self.web_search = WebSearchService(
                    provider=provider,
                    searxng_base_url=searxng_url,
                    tavily_api_key=tavily_key
                )
                logger.info(f"SecurityScanner configured with provider: {provider}")
            
            # 清理 target_domain，移除 http:// 或 https:// 前缀
            target_domain = target_domain.lower()
            if target_domain.startswith('https://'):
                target_domain = target_domain[8:]
            elif target_domain.startswith('http://'):
                target_domain = target_domain[7:]
            
            # 移除尾部斜杠
            if target_domain.endswith('/'):
                target_domain = target_domain[:-1]
                
            logger.info(f"开始安全扫描: {target_domain}, 包含子域名: {include_subdomains}")
            
            # 1. 直接爬取页面并收集外链
            crawled_pages, external_links = await self._crawl_pages_for_links(
                domain=target_domain,
                max_pages=max_pages,
                include_subdomains=include_subdomains,
                enhanced_mode=enhanced_mode,
                progress_callback=progress_callback,
                should_stop=should_stop
            )
            
            result.search_results = [p.to_dict() for p in crawled_pages]
            result.pages_scanned = len(crawled_pages)
            
            logger.info(f"共爬取 {len(crawled_pages)} 个页面，发现 {len(external_links)} 个外链")
            
            # 2. 分析每个页面
            for page in crawled_pages:
                # 检查是否停止
                if should_stop and should_stop():
                    break

                url = page.url
                title = page.title
                snippet = page.snippet
                
                # 让出控制权
                await asyncio.sleep(0.01)

                # 检查敏感信息
                if check_sensitive_info:
                    await self._check_sensitive_info(result, url, title, snippet)
                
                # 检查非法内容
                if check_illegal_content:
                    await self._check_illegal_content(result, url, title, snippet)
                
                # 检查错误信息
                if check_errors:
                    await self._check_error_patterns(result, url, title, snippet)
                    # 使用 LLM 检查错别字和表述错误
                    await self._check_text_errors_with_llm(result, url, title, snippet, db=db)
            
                # 分析阶段也更新进度
                if progress_callback:
                     await progress_callback({
                        'status': 'analyzing',
                        'current_url': url,
                        'pages_scanned': len(crawled_pages),
                        'issues_count': len(result.issues),
                        'latest_issues': [i.to_dict() for i in result.issues[-1:]] if result.issues else []
                    })
            
            # 3. 处理外链（外链已经在爬取阶段处理好了）
            if check_external_links:
                for link_info in external_links:
                    result.external_links.append(link_info)
                    
                    # 如果是可疑外链，添加安全问题
                    if link_info.get('suspicious'):
                        issue = SecurityIssue(
                            issue_type='suspicious_link',
                            severity='high',
                            title=f"发现可疑外链: {link_info['domain']}",
                            description=f"页面包含指向可疑域名的外部链接，可能是恶意链接或被黑客植入",
                            url=link_info['found_on'],
                            evidence=f"外链: {link_info['url']}",
                            recommendation="请立即检查此外链，确认是否为恶意链接或钓鱼链接"
                        )
                        result.add_issue(issue)
            
            # 4. 不再调用搜索引擎
            # await self._search_security_issues(result, domain)
            
            result.status = 'completed'
            result.scan_end = datetime.now()
            
            logger.info(f"安全扫描完成，共发现 {len(result.external_links)} 个外链，{len(result.issues)} 个安全问题")
            
        except Exception as e:
            logger.error(f"安全扫描失败: {e}")
            result.status = 'failed'
            result.error = str(e)
            result.scan_end = datetime.now()
        
        return result

    async def _crawl_pages_for_links(
        self,
        domain: str,
        max_pages: int = 500,
        include_subdomains: bool = False,
        enhanced_mode: bool = False,
        progress_callback: Optional[callable] = None,
        should_stop: Optional[callable] = None
    ) -> tuple[List[WebSearchResult], List[Dict]]:
        """
        递归爬取网站页面，收集页面信息和所有外链
        
        爬取逻辑：
        - 内链（*.domain）：递归爬取，直到没有新的URL为止
        - 外链：只爬取一页，记录下来但不继续深入
        
        Args:
            domain: 目标域名
            max_pages: 最大爬取内部页面数（防止无限爬取）
            include_subdomains: 是否包含子域名
            
        Returns:
            tuple: (内部页面列表, 外链信息列表)
        """
        internal_pages = []  # 内部页面
        external_links = []  # 外链信息列表
        visited_urls = set()  # 已访问的URL
        internal_queue = []  # 内部链接队列
        logger.info(f"DEBUG: _crawl_pages_for_links called for {domain}, max_pages={max_pages}")
        external_queue = []  # 外部链接队列（只爬取一页）
        crawled_external_domains = set()  # 已爬取的外部域名
        
        # 提取组织标识符用于判断内部链接
        target_org = self._extract_org_identifier(domain)
        
        # 初始化待爬取URL - 从主域名开始
        # 初始化待爬取URL - 从主域名开始
        for scheme in ['https', 'http']:
            internal_queue.append(f"{scheme}://{domain}")
            
            # 智能判断是否需要添加 www 前缀
            # 只有当域名是根域名时才尝试添加 www (例如 hbu.edu.cn -> www.hbu.edu.cn)
            # 对于已经是子域名的 (例如 cs.hbu.edu.cn)，通常不需要 www.cs.hbu.edu.cn，这会导致连接超时
            parts = domain.split('.')
            should_add_www = False
            
            if len(parts) <= 2:
                should_add_www = True
            elif len(parts) == 3 and parts[-1].lower() == 'cn' and parts[-2].lower() in ['edu', 'gov', 'com', 'org', 'net']:
                should_add_www = True
                
            if should_add_www and not domain.lower().startswith('www.'):
                internal_queue.append(f"{scheme}://www.{domain}")
        
        logger.info(f"开始递归爬取，目标域名: {domain}, 包含子域名: {include_subdomains}, 组织标识符: {target_org}")
        
        def is_internal_domain(check_domain: str) -> bool:
            """判断是否为内部域名"""
            check_domain = check_domain.lower()
            # 移除端口号
            if ':' in check_domain:
                check_domain = check_domain.split(':')[0]
            
            check_org = self._extract_org_identifier(check_domain)
            
            # HBU 域名别名归一化处理
            # 1. 处理完全相等的别名 (hbu.cn <=> hbu.edu.cn)
            check_domain_norm = check_domain
            reference_domain_norm = domain.lower()
            
            if target_org == 'hbu':
                # 将 .hbu.cn 结尾统一为 .hbu.edu.cn
                if check_domain_norm.endswith('.hbu.cn'):
                    check_domain_norm = check_domain_norm[:-7] + '.hbu.edu.cn'
                elif check_domain_norm == 'hbu.cn':
                    check_domain_norm = 'hbu.edu.cn'
                    
                if reference_domain_norm.endswith('.hbu.cn'):
                    reference_domain_norm = reference_domain_norm[:-7] + '.hbu.edu.cn'
                elif reference_domain_norm == 'hbu.cn':
                    reference_domain_norm = 'hbu.edu.cn'

            if include_subdomains:
                # 包含子域名模式
                
                # 标准子域名匹配
                if check_domain == domain.lower() or \
                   check_domain == f"www.{domain.lower()}" or \
                   check_domain.endswith('.' + domain.lower()) or \
                   check_org == target_org:
                    return True
                else:
                    # logger.debug(f"Rejecting subdomain: {check_domain} (Target: {domain}, Org: {target_org})")
                    return False
            else:
                # 不包含子域名：只匹配主域名及其直接别名
                can_crawl = (
                    check_domain_norm == reference_domain_norm or
                    check_domain_norm == f"www.{reference_domain_norm}"
                )
                if not can_crawl:
                     pass # logger.debug(f"Rejecting domain: {check_domain_norm} != {reference_domain_norm}")
                return can_crawl
        
        def is_valid_page_url(url: str) -> bool:
            """判断是否为有效的页面URL（排除资源文件）"""
            skip_extensions = [
                '.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg',
                '.woff', '.woff2', '.ttf', '.eot', '.pdf', '.doc', '.docx',
                '.xls', '.xlsx', '.zip', '.rar', '.mp3', '.mp4', '.avi', '.mov'
            ]
            url_lower = url.lower()
            return not any(url_lower.endswith(ext) for ext in skip_extensions)
        
        async def crawl_page(url: str) -> tuple[str, List[str], List[tuple]]:
            logger.info(f"DEBUG: crawl_page logic started for {url}")
            """
            爬取单个页面，返回页面内容和发现的链接
            
            Returns:
                tuple: (页面内容HTML, 内部链接列表, 外部链接列表[(url, domain, source)])
            """

            try:
                # 尝试获取页面
                html_content = ""
                used_enhanced_mode = False
                
                # 如果开启了增强模式，优先使用Playwright（如果可用）
                if enhanced_mode and PLAYWRIGHT_AVAILABLE:
                    if should_stop and should_stop():
                        return None, [], []
                    try:
                         # 在线程中运行同步Playwright
                        logger.info(f"使用增强模式(Playwright)爬取: {url}")
                        html_content = await asyncio.to_thread(self._fetch_with_playwright, url)
                        if html_content:
                            used_enhanced_mode = True
                    except Exception as e:
                        logger.warning(f"增强模式爬取失败，降级为普通模式: {e}")
                
                # 如果没用增强模式或增强模式失败，使用HTTPX
                if not used_enhanced_mode:
                    if should_stop and should_stop():
                        return None, [], []
                    try:
                        response = await self.http_client.get(
                            url, 
                            timeout=15.0,
                            headers=self._get_random_headers() # 使用随机Header
                        )
                        logger.info(f"DEBUG: HTTP GET {url} returned {response.status_code}")
                        if response.status_code != 200:
                            # 403/503自动切换增强模式 (如果还没试过)
                            if response.status_code in [403, 503] and PLAYWRIGHT_AVAILABLE and not enhanced_mode:
                                if should_stop and should_stop():
                                    return None, [], []
                                logger.info(f"检测到反爬({response.status_code})，自动尝试增强模式: {url}")
                                html_content = await asyncio.to_thread(self._fetch_with_playwright, url)
                                if html_content:
                                    used_enhanced_mode = True
                            
                            if not used_enhanced_mode:
                                return None, [], []
                        else:
                            # Check Content-Type
                            content_type = response.headers.get('content-type', '').lower()
                            if 'text/html' not in content_type and 'text/plain' not in content_type and 'application/xml' not in content_type and 'application/xhtml+xml' not in content_type:
                                logger.warning(f"Skipping {url}: invalid content-type {content_type}")
                                return None, [], []

                             # 尝试检测编码
                            encoding = response.encoding or 'utf-8'
                            if 'hbu.edu.cn' in url and encoding == 'ISO-8859-1':
                                 encoding = 'utf-8'
                            
                            
                            html_content = response.content.decode(encoding, errors='replace')
                            
                            # 智能检测：如果内容过短或包含特定关键字，且未启用增强模式，尝试切换到增强模式
                            if PLAYWRIGHT_AVAILABLE and not enhanced_mode:
                                should_retry = False
                                reason = ""
                                
                                # Check content length (small files might be loaders)
                                logger.info(f"DEBUG: Smart check for {url}, length: {len(html_content)}, enhanced_mode: {enhanced_mode}, available: {PLAYWRIGHT_AVAILABLE}")
                                if len(html_content) < 2048:
                                    should_retry = True
                                    reason = f"页面内容过短 ({len(html_content)} bytes)"
                                
                                # 检查关键字
                                if not should_retry:
                                    lower_content = html_content.lower()
                                    suspicious_keywords = [
                                        'enable javascript', 'need javascript', 'turn on javascript',
                                        '<noscript>', 'javascript is required', 'browser does not support'
                                    ]
                                    for kw in suspicious_keywords:
                                        if kw in lower_content:
                                            should_retry = True
                                            reason = f"发现关键字 '{kw}'"
                                            break
                                
                                if should_retry:
                                    if should_stop and should_stop():
                                        return None, [], []
                                    logger.info(f"智能检测触发: {reason}，自动尝试增强模式: {url}")
                                    try:
                                        new_content = await asyncio.to_thread(self._fetch_with_playwright, url)
                                        if new_content and len(new_content) > len(html_content):
                                            html_content = new_content
                                            used_enhanced_mode = True
                                            logger.info(f"增强模式重试成功，内容长度从 {len(response.content)} 增加到 {len(html_content)}")
                                    except Exception as e:
                                        logger.warning(f"智能切换增强模式失败: {e}")
                                        
                    except Exception as e:
                        logger.warning(f"HTTP请求异常 {url}: {e}")
                        # 异常时的自动切换
                        if PLAYWRIGHT_AVAILABLE and not enhanced_mode:
                            if should_stop and should_stop():
                                return None, [], []
                            logger.info(f"请求异常，自动尝试增强模式: {url}")
                            html_content = await asyncio.to_thread(self._fetch_with_playwright, url)
                            if html_content:
                                 used_enhanced_mode = True
                        
                        if not used_enhanced_mode:
                            return None, [], []

                if not html_content:
                    return None, [], [] 
                
                # Limit content size (simple check on string length)
                content = html_content 
                if len(content) > 5 * 1024 * 1024: # 5MB limit
                     logger.warning(f"Skipping {url}: content too large {len(content)} bytes")
                     return None, [], []
                     
                parsed = urlparse(url)
                url_domain = parsed.netloc.lower()
                
                # 使用 BeautifulSoup 提取链接，支持更多格式和规范化
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(content, 'html.parser')
                
                # 提取 base url，如果存在
                base_tag = soup.find('base')
                base_url = None
                if base_tag and base_tag.get('href'):
                    base_url = base_tag.get('href')
                
                all_links = []
                # 提取所有 href 和 src
                for tag in soup.find_all(True):
                    # 1. 标准属性
                    for attr in ['href', 'src', 'action', 'data-href', 'data-url']:
                        if tag.has_attr(attr):
                            val = tag.get(attr)
                            if val:
                                all_links.append(val)
                    
                    # 2. 启发式 JS 事件提取 (onclick, onmousedown 等)
                    for attr in tag.attrs:
                        if attr.startswith('on'): # onclick, onmousedown...
                            val = tag.get(attr)
                            if val:
                                # 提取 'url', "url", window.open('url'), location.href='url'
                                # 正则匹配多种可能的 URL 模式
                                patterns = [
                                    r"window\.open\(['\"]([^'\"]+)['\"]",
                                    r"window\.location=['\"]([^'\"]+)['\"]",
                                    r"location\.href=['\"]([^'\"]+)['\"]",
                                    r"href=['\"]([^'\"]+)['\"]",
                                    r"['\"](http[^'\"]+)['\"]", # 简单的 http 字符串
                                    r"['\"](/[a-zA-Z0-9_./-]+)['\"]" # 简单的绝对路径字符串
                                ]
                                for pat in patterns:
                                    matches = re.findall(pat, val)
                                    all_links.extend(matches)
                
                # 3. 提取 script 标签中的 URL
                for script in soup.find_all('script'):
                    if script.string:
                        # 查找 window.open, location.href 等
                        js_patterns = [
                            r"window\.open\(['\"]([^'\"]+)['\"]",
                            r"window\.location\s*=\s*['\"]([^'\"]+)['\"]",
                            r"location\.href\s*=\s*['\"]([^'\"]+)['\"]",
                        ]
                        for pat in js_patterns:
                            matches = re.findall(pat, script.string)
                            all_links.extend(matches)
                
                # --- 早期链接过滤 (用于判断是否需要穷尽重试) ---
                parsed = urlparse(url)
                url_domain = parsed.netloc.lower()
                
                # 快速判断是否内部链接 (简化版)
                def quick_is_internal(link_to_check: str) -> bool:
                    try:
                        p = urlparse(link_to_check)
                        d = p.netloc.lower()
                        if not d: return True # Relative
                        return d == url_domain or d.endswith('.' + url_domain.split('.')[-2] + '.' + url_domain.split('.')[-1])
                    except: return True
                
                # 统计有效内部页面链接 (排除资源文件)
                skip_extensions = {'.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg', '.woff', '.woff2', '.ttf', '.eot'}
                valid_internal_count = 0
                for link_to_check in set(all_links):
                    link_lower = link_to_check.lower()
                    # Skip resources
                    if any(link_lower.endswith(ext) for ext in skip_extensions): continue
                    # Skip anchors and js
                    if link_lower.startswith(('#', 'javascript:', 'mailto:', 'tel:')): continue
                    # Check if internal
                    if quick_is_internal(link_to_check):
                        valid_internal_count += 1
                
                logger.info(f"[穷尽策略判断] URL: {url}, 原始链接: {len(all_links)}, 有效内部页面链接: {valid_internal_count}")

                # --- 策略3: 穷尽式重试 (Aggressive Retry) ---
                # 如果有效内部链接太少 (< 5)，且支持 Playwright，则强制重试
                if PLAYWRIGHT_AVAILABLE and valid_internal_count < 5:
                    retry_reason = f"有效内部链接过少 ({valid_internal_count} < 5)"
                    
                    # 1. 如果之前没用增强模式，先试标准增强模式
                    if not used_enhanced_mode:
                        if should_stop and should_stop():
                            return None, [], []
                        logger.info(f"穷尽策略触发: {retry_reason}，强制重试增强模式: {url}")
                        try:
                            new_content = await asyncio.to_thread(self._fetch_with_playwright, url)
                            if new_content and len(new_content) > len(html_content):
                                html_content = new_content
                                used_enhanced_mode = True
                                # 递归重新提取链接 (注意：这里需要简单的递归或重置逻辑，为简化直接覆盖 all_links)
                                # 重新解析 (简化版)
                                soup = BeautifulSoup(html_content, 'html.parser')
                                all_links = [] # Reset
                                for tag in soup.find_all(True):
                                    for attr in ['href', 'src', 'action', 'data-href', 'data-url']:
                                        if tag.has_attr(attr):
                                            val = tag.get(attr)
                                            if val: all_links.append(val)
                                # 重新统计有效内部链接
                                valid_internal_count = 0
                                for link_to_check in set(all_links):
                                    link_lower = link_to_check.lower()
                                    if any(link_lower.endswith(ext) for ext in skip_extensions): continue
                                    if link_lower.startswith(('#', 'javascript:', 'mailto:', 'tel:')): continue
                                    if quick_is_internal(link_to_check):
                                        valid_internal_count += 1
                                logger.info(f"[穷尽策略重试后] 有效内部页面链接: {valid_internal_count}")
                        except Exception as e:
                            logger.warning(f"强制增强模式失败: {e}")

                    # 2. 如果已经用了增强模式(或重试后)仍然少，尝试移动端模拟 (Mobile User-Agent)
                    if valid_internal_count < 5:
                         if should_stop and should_stop():
                            return None, [], []
                         logger.info(f"穷尽策略升级: 有效链接仍不足 ({valid_internal_count})，尝试移动端模拟: {url}")
                         try:
                            new_content = await asyncio.to_thread(self._fetch_with_playwright, url, is_mobile=True)
                            if new_content:
                                html_content = new_content
                                # 再次提取
                                soup = BeautifulSoup(html_content, 'html.parser')
                                all_links = [] # Reset
                                for tag in soup.find_all(True):
                                     for attr in ['href', 'src', 'action', 'data-href', 'data-url']:
                                        if tag.has_attr(attr):
                                            val = tag.get(attr)
                                            if val: all_links.append(val)
                         except Exception as e:
                             logger.warning(f"移动端模拟失败: {e}")
                
                internal_links = []
                external_links_found = []
                
                for link in all_links:
                    try:
                        link = link.strip()
                        if not link:
                            continue
                            
                        # 处理 base url
                        if base_url and not link.startswith(('http://', 'https://', '//', 'javascript:', 'mailto:', 'tel:', '#')):
                            # 如果有 base tag，且 link 是相对路径，将其拼接
                             from urllib.parse import urljoin
                             link = urljoin(base_url, link)
                        
                        # 规范化链接
                        if link.startswith('//'):
                            link = 'https:' + link
                        elif link.startswith('/'):
                            link = f"{parsed.scheme}://{url_domain}{link}"
                        elif link.startswith('#'):
                            continue
                        elif link.startswith('javascript:'):
                            continue
                        elif link.startswith('mailto:'):
                            continue
                        elif link.startswith('tel:'):
                            continue
                        elif not link.lower().startswith(('http://', 'https://')):
                             # 处理相对路径 (files/abc.html)
                             if base_url:
                                 pass # 已经在上面处理过了
                             else:
                                 # 相对于当前页面URL
                                 from urllib.parse import urljoin
                                 link = urljoin(url, link)
                        
                        # 移除URL中的锚点
                        link = link.split('#')[0]
                        if not link:
                            continue
                        
                        link_parsed = urlparse(link)
                        link_domain = link_parsed.netloc.lower()
                        
                        if not link_domain:
                            continue
                        
                        # 判断是内部链接还是外部链接
                        if is_internal_domain(link_domain):
                            if is_valid_page_url(link):
                                internal_links.append(link)
                        else:
                            # 检查是否为同组织（但非目标）的域名
                            # 如果是同组织域名，则不视为外链，也不进行爬取（忽略）
                            is_same_org = False
                            
                            # HBU 特殊处理：只要是 hbu.cn 或 hbu.edu.cn 的后缀，都视为同组织
                            if target_org == 'hbu':
                                if (link_domain.endswith('.hbu.cn') or 
                                    link_domain == 'hbu.cn' or 
                                    link_domain.endswith('.hbu.edu.cn') or 
                                    link_domain == 'hbu.edu.cn'):
                                    is_same_org = True
                            
                            # 通用同组织检查 (check_org == target_org)
                            link_org = self._extract_org_identifier(link_domain)
                            if link_org == target_org:
                                is_same_org = True

                            if not is_same_org:
                                external_links_found.append((link, link_domain, url))
                            
                    except Exception:
                        continue
                
                return content, internal_links, external_links_found
                
            except Exception as e:
                logger.debug(f"爬取页面失败 {url}: {e}")
                return None, [], []
        
        # 第一阶段：递归爬取内部页面
        logger.info("阶段1: 递归爬取内部页面...")
        # 第一阶段：递归爬取内部页面
        logger.info("阶段1: 递归爬取内部页面...")
        while internal_queue:
            if max_pages > 0 and len(internal_pages) >= max_pages:
                break
            
            # 检查是否停止
            if should_stop and should_stop():
                logger.info("收到停止信号，停止爬取")
                break

            url = internal_queue.pop(0)
            
            if url in visited_urls:
                continue
            visited_urls.add(url)
            
            # 检查URL域名是否为内部域名
            try:
                parsed = urlparse(url)
                url_domain = parsed.netloc.lower()
                if not is_internal_domain(url_domain):
                    continue
            except:
                continue
            
            # 让出控制权
            await asyncio.sleep(0.1)

            logger.info(f"DEBUG: Popped from queue: {url}")
            logger.info(f"DEBUG: Crawling {url}...")
            logger.info(f"爬取内部页面 [{len(internal_pages)+1}]: {url}")

            # 在爬取前更新进度，让前端知道正在处理哪个URL
            if progress_callback:
                try:
                    await progress_callback({
                        'status': 'scanning',
                        'current_url': url,
                        'pages_scanned': len(internal_pages),
                        'external_links_count': len(external_queue),
                        'issues_count': len(result.issues) if 'result' in locals() else 0
                    })
                except Exception as e:
                    logger.warning(f"进度回调失败: {e}")
            
            try:
                content, new_internal_links, new_external_links = await crawl_page(url)
            except Exception as e:
                logger.info(f"DEBUG: Crawl failed for {url}: {e}")
                continue
            
            if content:
                logger.info(f"DEBUG: Successfully crawled {url}, found {len(new_internal_links)} internal links")
                # 提取页面信息
                title_match = re.search(r'<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
                title = title_match.group(1).strip() if title_match else url_domain
                
                # 提取描述
                desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                if not desc_match:
                    desc_match = re.search(r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']description["\']', content, re.IGNORECASE)
                
                if desc_match:
                    snippet = desc_match.group(1).strip()
                else:
                    text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
                    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
                    text = re.sub(r'<[^>]+>', ' ', text)
                    text = re.sub(r'\s+', ' ', text).strip()
                    snippet = text[:300] if len(text) > 300 else text
                
                internal_pages.append(WebSearchResult(
                    title=title,
                    url=url,
                    snippet=snippet,
                    score=1.0,
                    domain=url_domain
                ))

                # 收集外部链接（去重）
                for ext_link, ext_domain, source in new_external_links:
                    if ext_link not in visited_urls:
                        # 避免重复添加到队列
                        is_in_queue = False
                        for q_link, _, _ in external_queue:
                            if q_link == ext_link:
                                is_in_queue = True
                                break
                        if not is_in_queue:
                            external_queue.append((ext_link, ext_domain, source))

                # 更新进度
                if progress_callback:
                    await progress_callback({
                        'status': 'scanning',
                        'current_url': url,
                        'pages_scanned': len(internal_pages),
                        'external_links_count': len(external_queue),
                        'latest_external_links': [
                            {'url': l[0], 'domain': l[1]} 
                            for l in new_external_links[:100]  # 增加一次性返回的外链数量限制
                        ]
                    })
                
                # 添加新发现的内部链接到队列
                for link in new_internal_links:
                    if link not in visited_urls and link not in internal_queue:
                        internal_queue.append(link)
        
        logger.info(f"内部页面爬取完成，共爬取 {len(internal_pages)} 个页面，发现 {len(external_queue)} 个外链")
        
        # 第二阶段：爬取外部链接（每个外链只爬取一页）
        logger.info("阶段2: 爬取外部链接（每个只爬取一页）...")
        # 第二阶段：爬取外部链接（每个外链只爬取一页）
        logger.info("阶段2: 爬取外部链接（每个只爬取一页）...")
        for ext_url, ext_domain, source_url in external_queue:
            # 检查是否停止
            if should_stop and should_stop():
                break

            if ext_url in visited_urls:
                continue
            
            # 每个外部域名只爬取一次
            if ext_domain in crawled_external_domains:
                # 仍然记录这个外链，但不重复爬取
                external_links.append({
                    'url': ext_url,
                    'domain': ext_domain,
                    'found_on': source_url,
                    'suspicious': False,
                    'reason': None,
                    'crawled': False
                })
                continue
            
            visited_urls.add(ext_url)
            crawled_external_domains.add(ext_domain)
            
            logger.info(f"爬取外链 [{len(crawled_external_domains)}]: {ext_url}")
            
            # 检查是否为可疑域名
            is_suspicious = False
            suspicious_reason = None
            for pattern in SUSPICIOUS_DOMAINS:
                if re.match(pattern, ext_domain, re.IGNORECASE):
                    is_suspicious = True
                    suspicious_reason = '可疑短链接或免费域名'
                    break
            
            external_links.append({
                'url': ext_url,
                'domain': ext_domain,
                'found_on': source_url,
                'suspicious': is_suspicious,
                'reason': suspicious_reason,
                'crawled': True
            })
        
        # 添加未爬取的外链（同一域名的其他链接）
        for ext_url, ext_domain, source_url in external_queue:
            if ext_url not in visited_urls:
                is_suspicious = False
                suspicious_reason = None
                for pattern in SUSPICIOUS_DOMAINS:
                    if re.match(pattern, ext_domain, re.IGNORECASE):
                        is_suspicious = True
                        suspicious_reason = '可疑短链接或免费域名'
                        break
                
                external_links.append({
                    'url': ext_url,
                    'domain': ext_domain,
                    'found_on': source_url,
                    'suspicious': is_suspicious,
                    'reason': suspicious_reason,
                    'crawled': False
                })
        
        logger.info(f"爬取完成，共爬取 {len(internal_pages)} 个内部页面，发现 {len(external_links)} 个外链")
        return internal_pages, external_links
    

        

            

    
    async def _check_sensitive_info(
        self,
        result: SecurityScanResult,
        url: str,
        title: str,
        content: str
    ):
        '''检查敏感信息泄露'''
        text = f"{title} {content}"
        
        for pattern_name, pattern_info in SENSITIVE_PATTERNS.items():
            matches = re.findall(pattern_info['pattern'], text, re.IGNORECASE)
            if matches:
                # 脱敏处理证据
                evidence = self._mask_sensitive_data(matches[0])
                
                issue = SecurityIssue(
                    issue_type='sensitive_info',
                    severity=pattern_info['severity'],
                    title=f"发现{pattern_info['description']}泄露",
                    description=f"在页面中发现可能的{pattern_info['description']}信息泄露",
                    url=url,
                    evidence=evidence,
                    recommendation=f"请检查并移除或脱敏处理{pattern_info['description']}信息"
                )
                result.add_issue(issue)
    
    async def _check_illegal_content(
        self,
        result: SecurityScanResult,
        url: str,
        title: str,
        content: str
    ):
        '''检查非法/敏感内容'''
        text = f"{title} {content}".lower()
        
        for keyword in ILLEGAL_KEYWORDS:
            if keyword.lower() in text:
                issue = SecurityIssue(
                    issue_type='illegal_content',
                    severity='high',
                    title=f"发现可疑关键词: {keyword}",
                    description=f"页面内容中包含可疑关键词'{keyword}'，可能存在非法内容",
                    url=url,
                    evidence=f"关键词: {keyword}",
                    recommendation="请检查页面内容，确认是否存在非法或不当内容"
                )
                result.add_issue(issue)
    
    async def _check_text_errors_with_llm(
        self,
        result: SecurityScanResult,
        url: str,
        title: str,
        content: str,
        db: Optional[Session] = None
    ):
        '''使用 LLM 检查错别字和表述错误'''
        try:
            llm_client = await get_llm_client(db=db)
            
            # 构建提示词
            prompt = f'''
请仔细分析以下网页内容，检测是否存在严重的错别字、语法错误或不当表述。
重点关注：
1. 明显的错别字（如"登录"写成"登陆"且语境不符，"账号"写成"帐号"等不规范用法，或者完全错误的字）
2. 严重的语法错误导致歧义
3. 政治敏感或不当的表述

内容标题: {title}
内容摘要: {content}

如果发现问题，请按以下 JSON 格式返回（不要返回 markdown，只返回 JSON）：
{{
    "found": true,
    "issues": [
        {{
            "type": "typo" | "grammar" | "inappropriate",
            "text": "有问题的文本片段",
            "correction": "建议修改",
            "reason": "错误原因"
        }}
    ]
}}
如果没有发现明显问题，返回：
{{
    "found": false
}}
'''
            # 调用 LLM
            # 注意：实际生产中可能需要更长的 text 或完整页面内容，这里仅使用 snippet
            response_text = await llm_client.generate_answer(
                query="检测错别字和不当表述",
                context=prompt,
                system_prompt="你是一个专业的文本校对助手，只输出 JSON 格式的结果。"
            )
            
            # 解析 JSON 响应
            import json
            
            # 这个简单的清理是为了处理 LLM 可能返回 ```json ... ``` 的情况
            cleaned_response = response_text.strip()
            if cleaned_response.startswith('```'):
                cleaned_response = cleaned_response.split('\n', 1)[1]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response.rsplit('\n', 1)[0]
                
            try:
                data = json.loads(cleaned_response)
                if data.get('found') and data.get('issues'):
                    for issue in data['issues']:
                        security_issue = SecurityIssue(
                            issue_type='text_error',
                            severity='low',  # 错别字通常是低风险，除非引起歧义
                            title=f"发现文本错误: {issue.get('type', 'typo')}",
                            description=f"检测到可能的文本错误：{issue.get('reason', '未说明')}",
                            url=url,
                            evidence=f"原文: {issue.get('text', 'N/A')} -> 建议: {issue.get('correction', 'N/A')}",
                            recommendation=f"请修改为: {issue.get('correction')}"
                        )
                        result.add_issue(security_issue)
            except json.JSONDecodeError:
                logger.warning(f"LLM 返回的 JSON 解析失败: {response_text[:100]}...")
                
        except Exception as e:
            logger.warning(f"LLM 文本检测失败: {e}")

    async def _check_error_patterns(
        self,
        result: SecurityScanResult,
        url: str,
        title: str,
        content: str
    ):
        '''检查错误信息泄露'''
        text = f"{title} {content}"
        
        for pattern in ERROR_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                issue = SecurityIssue(
                    issue_type='error_exposure',
                    severity='medium',
                    title="发现错误信息泄露",
                    description="页面可能暴露了系统错误信息，这可能帮助攻击者了解系统架构",
                    url=url,
                    evidence=f"匹配模式: {pattern}",
                    recommendation="请配置适当的错误处理，避免向用户展示详细错误信息"
                )
                result.add_issue(issue)
                break  # 每个页面只报告一次错误泄露
    
    def _extract_org_identifier(self, domain: str) -> str:
        '''
        提取域名的组织标识符
        
        例如:
        - hbu.edu.cn -> hbu
        - hbu.cn -> hbu
        - www.hbu.edu.cn -> hbu
        - itc.hbu.edu.cn -> hbu
        - baidu.com -> baidu
        - www.baidu.com -> baidu
        '''
        domain = domain.lower().strip()
        parts = domain.split('.')
        
        # 移除 www 前缀
        if parts[0] == 'www':
            parts = parts[1:]
        
        # 常见的顶级域名和二级域名后缀
        tld_suffixes = {'com', 'cn', 'net', 'org', 'edu', 'gov', 'ac', 'co', 'io', 'info', 'biz'}
        
        # 从后往前找，跳过所有 TLD 后缀，找到组织标识符
        # 例如：hbu.edu.cn -> 跳过 cn, edu -> 得到 hbu
        # 例如：baidu.com -> 跳过 com -> 得到 baidu
        org_index = 0
        for i in range(len(parts) - 1, -1, -1):
            if parts[i] not in tld_suffixes:
                org_index = i
                break
        
        # 返回组织标识符
        return parts[org_index] if org_index < len(parts) else parts[0]
    
    async def _search_security_issues(self, result: SecurityScanResult, domain: str):
        '''搜索已知的安全问题'''
        # 使用更简单的搜索查询，避免复杂操作符导致搜索引擎报错
        security_queries = [
            f'{domain} error exception warning',
            f'{domain} sql log bak',
            f'{domain} password 密码 admin',
            f'{domain} admin login backend',
        ]
        
        for query in security_queries:
            try:
                search_results = await self.web_search.search(
                    query=query,
                    max_results=5,
                    language="zh"
                )
                
                # 过滤结果，只保留目标域名的页面
                for item in search_results:
                    try:
                        from urllib.parse import urlparse
                        parsed = urlparse(item.url)
                        if domain.lower() not in parsed.netloc.lower():
                            continue
                    except Exception:
                        continue
                    
                    # 检查是否发现敏感文件
                    if any(ext in item.url.lower() for ext in ['.sql', '.log', '.bak', '.env', '.config']):
                        issue = SecurityIssue(
                            issue_type='sensitive_file',
                            severity='critical',
                            title="发现敏感文件暴露",
                            description=f"搜索引擎索引了可能包含敏感信息的文件",
                            url=item.url,
                            evidence=f"文件URL: {item.url}",
                            recommendation="请立即检查并移除敏感文件的公开访问权限"
                        )
                        result.add_issue(issue)
                    
                    # 检查管理后台暴露
                    if any(path in item.url.lower() for path in ['/admin', '/backend', '/manage', '/wp-admin']):
                        issue = SecurityIssue(
                            issue_type='admin_exposure',
                            severity='medium',
                            title="发现管理后台入口",
                            description="搜索引擎索引了管理后台页面",
                            url=item.url,
                            evidence=f"后台URL: {item.url}",
                            recommendation="建议限制管理后台的访问权限，或使用robots.txt禁止索引"
                        )
                        result.add_issue(issue)
                        
            except Exception as e:
                logger.warning(f"安全搜索失败 {query}: {e}")
                continue
    
    def _mask_sensitive_data(self, data: str) -> str:
        '''脱敏处理敏感数据'''
        if len(data) <= 4:
            return '*' * len(data)
        return data[:2] + '*' * (len(data) - 4) + data[-2:]
    
    async def _crawl_main_page(self, domain: str) -> List[WebSearchResult]:
        '''
        直接爬取网站主页作为备用方案
        
        Args:
            domain: 目标域名
            
        Returns:
            List[WebSearchResult]: 模拟的搜索结果
        '''
        results = []
        
        # 尝试 https 和 http
        for scheme in ['https', 'http']:
            try:
                url = f"{scheme}://{domain}"
                logger.info(f"尝试直接爬取: {url}")
                
                response = await self.http_client.get(url)
                if response.status_code == 200:
                    content = response.text
                    
                    # 提取标题
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
                    title = title_match.group(1).strip() if title_match else domain
                    
                    # 提取描述或正文片段
                    desc_match = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    if not desc_match:
                        desc_match = re.search(r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']description["\']', content, re.IGNORECASE)
                    
                    if desc_match:
                        snippet = desc_match.group(1).strip()
                    else:
                        # 提取正文前500字符
                        text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
                        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
                        text = re.sub(r'<[^>]+>', ' ', text)
                        text = re.sub(r'\s+', ' ', text).strip()
                        snippet = text[:500] if len(text) > 500 else text
                    
                    results.append(WebSearchResult(
                        title=title,
                        url=url,
                        snippet=snippet,
                        score=1.0,
                        domain=domain
                    ))
                    
                    # 提取页面内的链接
                    links = re.findall(r'href=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    for link in links[:20]:  # 最多取20个链接
                        try:
                            if link.startswith('/'):
                                full_url = f"{scheme}://{domain}{link}"
                            elif link.startswith(f'{scheme}://{domain}'):
                                full_url = link
                            else:
                                continue
                            
                            # 获取链接页面的标题
                            link_title = link.split('/')[-1] or domain
                            
                            results.append(WebSearchResult(
                                title=link_title,
                                url=full_url,
                                snippet="",
                                score=0.5,
                                domain=domain
                            ))
                        except Exception:
                            continue
                    
                    logger.info(f"直接爬取成功，获取 {len(results)} 个页面")
                    return results
                    
            except Exception as e:
                logger.warning(f"直接爬取 {scheme}://{domain} 失败: {e}")
                continue
        
        return results
    
    async def close(self):
        # 关闭资源
        await self.http_client.aclose()
        await self.web_search.close()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
