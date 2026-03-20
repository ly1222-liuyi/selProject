"""
增强爬虫服务 - 多策略爬虫
支持 requests、Crawl4AI、Playwright 三种爬虫策略
自动根据提取结果选择最佳策略
"""

import logging
import re
import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
from urllib.parse import urlparse, urljoin
from datetime import datetime
import time

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


# ============================================================================
# 数据模型
# ============================================================================

@dataclass
class StrategyResult:
    """策略执行结果"""
    success: bool
    html: str
    content: str
    links: List[str]
    strategy_name: str
    error: Optional[str] = None
    execution_time: float = 0.0


@dataclass
class CrawlResult:
    """爬取结果"""
    success: bool
    url: str
    title: str
    content: str
    html: str
    links: List[str]
    strategy_used: str
    strategies_tried: List[str] = field(default_factory=list)
    link_counts: Dict[str, int] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class LinkInfo:
    """链接信息"""
    url: str
    title: str
    publish_date: Optional[str] = None


@dataclass
class PreviewResult:
    """预览结果"""
    success: bool
    url: str
    title: str
    content_preview: str
    content_length: int
    links: List[LinkInfo]
    total_links: int
    strategy_used: str
    strategies_tried: List[str] = field(default_factory=list)
    link_counts: Dict[str, int] = field(default_factory=dict)
    error: Optional[str] = None


# ============================================================================
# 增强链接提取器
# ============================================================================

class EnhancedLinkExtractor:
    """
    增强链接提取器
    从HTML中提取所有可能的链接，包括：
    - <a> 标签
    - onclick 处理器
    - data-href/data-url 属性
    - 内联 JavaScript
    - iframe/frame/area 标签
    """
    
    def __init__(self):
        # URL 模式匹配
        self.url_pattern = re.compile(
            r'https?://[^\s<>"\'`\)\]\}]+',
            re.IGNORECASE
        )
        # JavaScript 中的 URL 模式
        self.js_url_patterns = [
            re.compile(r'window\.location\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(r'window\.location\.href\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(r'location\.href\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(r'window\.open\s*\(\s*["\']([^"\']+)["\']', re.IGNORECASE),
            re.compile(r'href\s*[=:]\s*["\']([^"\']+)["\']', re.IGNORECASE),
        ]
    
    def extract_links(self, html: str, base_url: str) -> List[str]:
        """
        从HTML中提取所有链接
        
        Args:
            html: HTML内容
            base_url: 基础URL（用于转换相对URL）
            
        Returns:
            List[str]: 去重后的链接列表
        """
        all_links: Set[str] = set()
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 1. 从 <a> 标签提取
            all_links.update(self._extract_from_a_tags(soup, base_url))
            
            # 2. 从 onclick 处理器提取
            all_links.update(self._extract_from_onclick(soup, base_url))
            
            # 3. 从 data 属性提取
            all_links.update(self._extract_from_data_attrs(soup, base_url))
            
            # 4. 从 iframe/frame/area 标签提取
            all_links.update(self._extract_from_frame_tags(soup, base_url))
            
            # 5. 从内联 JavaScript 提取
            all_links.update(self._extract_from_inline_js(soup, base_url))
            
            # 6. 从 script 标签中的 URL 提取
            all_links.update(self._extract_from_scripts(soup, base_url))
            
        except Exception as e:
            logger.error(f"链接提取失败: {e}")
        
        # 过滤和去重
        filtered_links = self._filter_links(all_links, base_url)
        
        logger.info(f"从 {base_url} 提取了 {len(filtered_links)} 个有效链接")
        return list(filtered_links)
    
    def _extract_from_a_tags(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从 <a> 标签提取链接"""
        links = set()
        for tag in soup.find_all('a', href=True):
            href = tag.get('href', '').strip()
            if href:
                absolute_url = self._to_absolute_url(href, base_url)
                if absolute_url:
                    links.add(absolute_url)
        return links
    
    def _extract_from_onclick(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从 onclick 处理器提取链接"""
        links = set()
        for tag in soup.find_all(onclick=True):
            onclick = tag.get('onclick', '')
            # 提取 onclick 中的 URL
            for pattern in self.js_url_patterns:
                matches = pattern.findall(onclick)
                for match in matches:
                    absolute_url = self._to_absolute_url(match, base_url)
                    if absolute_url:
                        links.add(absolute_url)
            # 直接匹配 URL
            url_matches = self.url_pattern.findall(onclick)
            for url in url_matches:
                links.add(url)
        return links
    
    def _extract_from_data_attrs(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从 data-href, data-url, data-link 等属性提取链接"""
        links = set()
        data_attrs = ['data-href', 'data-url', 'data-link', 'data-src', 'data-target']
        
        for attr in data_attrs:
            for tag in soup.find_all(attrs={attr: True}):
                value = tag.get(attr, '').strip()
                if value:
                    absolute_url = self._to_absolute_url(value, base_url)
                    if absolute_url:
                        links.add(absolute_url)
        return links
    
    def _extract_from_frame_tags(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从 iframe, frame, area 标签提取链接"""
        links = set()
        
        # iframe 和 frame
        for tag in soup.find_all(['iframe', 'frame'], src=True):
            src = tag.get('src', '').strip()
            if src:
                absolute_url = self._to_absolute_url(src, base_url)
                if absolute_url:
                    links.add(absolute_url)
        
        # area 标签
        for tag in soup.find_all('area', href=True):
            href = tag.get('href', '').strip()
            if href:
                absolute_url = self._to_absolute_url(href, base_url)
                if absolute_url:
                    links.add(absolute_url)
        
        return links
    
    def _extract_from_inline_js(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从内联 JavaScript 提取链接"""
        links = set()
        
        # 查找所有 script 标签
        for script in soup.find_all('script'):
            if script.string:
                js_content = script.string
                # 使用 JS URL 模式提取
                for pattern in self.js_url_patterns:
                    matches = pattern.findall(js_content)
                    for match in matches:
                        absolute_url = self._to_absolute_url(match, base_url)
                        if absolute_url:
                            links.add(absolute_url)
        
        return links
    
    def _extract_from_scripts(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """从 script 标签内容中提取 URL"""
        links = set()
        
        for script in soup.find_all('script'):
            if script.string:
                # 直接匹配 URL 模式
                url_matches = self.url_pattern.findall(script.string)
                for url in url_matches:
                    # 清理 URL（移除尾部的特殊字符）
                    url = url.rstrip('.,;:!?')
                    if self._is_valid_page_url(url):
                        links.add(url)
        
        return links
    
    def _to_absolute_url(self, url: str, base_url: str) -> Optional[str]:
        """将相对 URL 转换为绝对 URL"""
        if not url:
            return None
        
        # 跳过特殊协议
        if url.startswith(('javascript:', 'mailto:', 'tel:', 'data:', '#', 'void(')):
            return None
        
        try:
            # 转换为绝对 URL
            absolute_url = urljoin(base_url, url)
            
            # 验证 URL 格式
            parsed = urlparse(absolute_url)
            if parsed.scheme in ['http', 'https'] and parsed.netloc:
                # 移除 fragment
                return f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            
        except Exception:
            pass
        
        return None
    
    def _filter_links(self, links: Set[str], base_url: str, include_subdomains: bool = True) -> Set[str]:
        """
        过滤链接：保留同域名或同根域名的有效页面链接
        
        Args:
            links: 链接集合
            base_url: 基础URL
            include_subdomains: 是否包含子域名链接（默认True）
        """
        filtered = set()
        base_domain = urlparse(base_url).netloc
        
        # 提取组织域名（如 hbu）
        base_org_domain = self._get_org_domain(base_domain)
        
        for link in links:
            try:
                parsed = urlparse(link)
                link_domain = parsed.netloc
                
                # 检查是否是IP地址（内网或公网）- 直接包含
                if self._is_ip_address(link_domain):
                    if self._is_valid_page_url(link):
                        filtered.add(link)
                    continue
                
                # 检查域名匹配
                if include_subdomains:
                    # 包含子域名：检查是否属于同一组织
                    link_org_domain = self._get_org_domain(link_domain)
                    if link_org_domain != base_org_domain:
                        continue
                else:
                    # 严格模式：只保留完全相同的域名
                    if link_domain != base_domain:
                        continue
                
                # 检查是否是有效的页面 URL
                if self._is_valid_page_url(link):
                    filtered.add(link)
                    
            except Exception:
                continue
        
        return filtered
    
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
    
    def _get_root_domain(self, domain: str) -> str:
        """
        提取根域名
        例如：
        - itc.hbu.cn -> hbu.cn
        - wx.s.hbu.cn -> hbu.cn
        - hbu.edu.cn -> hbu.edu.cn
        - www.example.com -> example.com
        """
        if not domain:
            return ""
        
        parts = domain.lower().split('.')
        
        # 处理特殊的二级域名（如 .edu.cn, .com.cn, .org.cn 等）
        special_second_level = {'edu', 'com', 'org', 'net', 'gov', 'ac'}
        
        if len(parts) >= 3:
            # 检查是否是特殊的二级域名
            if parts[-2] in special_second_level and parts[-1] == 'cn':
                # 如 hbu.edu.cn -> hbu.edu.cn
                return '.'.join(parts[-3:])
            else:
                # 如 itc.hbu.cn -> hbu.cn
                return '.'.join(parts[-2:])
        elif len(parts) == 2:
            return domain
        else:
            return domain
    
    def _is_valid_page_url(self, url: str) -> bool:
        """检查是否是有效的页面 URL（排除资源文件）"""
        # 排除的文件扩展名
        excluded_extensions = {
            '.css', '.js', '.jpg', '.jpeg', '.png', '.gif', '.svg', '.ico',
            '.woff', '.woff2', '.ttf', '.eot', '.pdf', '.doc', '.docx',
            '.xls', '.xlsx', '.ppt', '.pptx', '.zip', '.rar', '.7z',
            '.mp3', '.mp4', '.avi', '.mov', '.wmv', '.flv', '.swf',
            '.xml', '.json', '.rss', '.atom'
        }
        
        try:
            parsed = urlparse(url)
            path = parsed.path.lower()
            
            # 检查扩展名
            for ext in excluded_extensions:
                if path.endswith(ext):
                    return False
            
            return True
            
        except Exception:
            return False
    
    def extract_links_with_info(self, html: str, base_url: str) -> List[LinkInfo]:
        """
        提取链接及其附加信息（标题、日期）
        
        Args:
            html: HTML内容
            base_url: 基础URL
            
        Returns:
            List[LinkInfo]: 链接信息列表
        """
        link_infos = []
        seen_urls = set()
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            base_domain = urlparse(base_url).netloc
            base_org_domain = self._get_org_domain(base_domain)
            
            for a_tag in soup.find_all('a', href=True):
                href = a_tag.get('href', '').strip()
                if not href:
                    continue
                
                absolute_url = self._to_absolute_url(href, base_url)
                if not absolute_url:
                    continue
                
                link_domain = urlparse(absolute_url).netloc
                
                # 检查是否是IP地址 - 直接包含
                is_ip = self._is_ip_address(link_domain)
                
                if not is_ip:
                    # 保留同组织域名链接（hbu.cn 和 hbu.edu.cn 视为同一组织）
                    link_org_domain = self._get_org_domain(link_domain)
                    if link_org_domain != base_org_domain:
                        continue
                
                # 检查是否是有效页面 URL
                if not self._is_valid_page_url(absolute_url):
                    continue
                
                # 去重
                if absolute_url in seen_urls:
                    continue
                seen_urls.add(absolute_url)
                
                # 提取标题
                title = a_tag.get_text(strip=True) or "无标题"
                title = title[:100]  # 限制长度
                
                # 尝试提取日期
                publish_date = self._extract_date_near_link(a_tag, absolute_url)
                
                link_infos.append(LinkInfo(
                    url=absolute_url,
                    title=title,
                    publish_date=publish_date
                ))
            
        except Exception as e:
            logger.error(f"提取链接信息失败: {e}")
        
        return link_infos
    
    def _extract_date_near_link(self, a_tag, url: str) -> Optional[str]:
        """从链接附近提取日期"""
        # 方法1：从 URL 中提取日期
        date_patterns = [
            r'/(\d{4})[/-](\d{2})[/-](\d{2})/',
            r'/(\d{4})(\d{2})(\d{2})/',
            r'date=(\d{4})[/-](\d{2})[/-](\d{2})',
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, url)
            if match:
                groups = match.groups()
                if len(groups) == 3:
                    return f"{groups[0]}-{groups[1]}-{groups[2]}"
        
        # 方法2：从父元素文本中提取日期
        parent = a_tag.parent
        if parent:
            parent_text = parent.get_text()
            date_match = re.search(r'(\d{4})[年/-](\d{1,2})[月/-](\d{1,2})', parent_text)
            if date_match:
                year, month, day = date_match.groups()
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        
        return None


# ============================================================================
# 爬虫策略基类
# ============================================================================

class CrawlStrategy(ABC):
    """爬虫策略基类"""
    
    @abstractmethod
    async def crawl(self, url: str) -> StrategyResult:
        """执行爬取"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """策略名称"""
        pass
    
    @property
    def is_available(self) -> bool:
        """策略是否可用"""
        return True


# ============================================================================
# 简单爬虫策略 (requests + BeautifulSoup)
# ============================================================================

class SimpleStrategy(CrawlStrategy):
    """
    简单爬虫策略
    使用 requests + BeautifulSoup，适合静态页面
    """
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })
        self.link_extractor = EnhancedLinkExtractor()
    
    @property
    def name(self) -> str:
        return "simple"
    
    async def crawl(self, url: str) -> StrategyResult:
        """使用 requests 爬取页面"""
        start_time = time.time()
        
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()
            
            # 自动检测编码
            response.encoding = response.apparent_encoding or 'utf-8'
            html = response.text
            
            # 解析内容
            soup = BeautifulSoup(html, 'html.parser')
            
            # 移除 script 和 style
            for tag in soup(['script', 'style']):
                tag.decompose()
            
            content = soup.get_text(separator='\n', strip=True)
            
            # 提取链接
            links = self.link_extractor.extract_links(html, url)
            
            execution_time = time.time() - start_time
            
            return StrategyResult(
                success=True,
                html=html,
                content=content,
                links=links,
                strategy_name=self.name,
                execution_time=execution_time
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"SimpleStrategy 爬取失败 {url}: {e}")
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error=str(e),
                execution_time=execution_time
            )


# ============================================================================
# Crawl4AI 爬虫策略
# ============================================================================

class Crawl4AIStrategy(CrawlStrategy):
    """
    Crawl4AI 爬虫策略
    支持部分 JavaScript 渲染
    """
    
    def __init__(self, timeout: int = 45):
        self.timeout = timeout
        self.link_extractor = EnhancedLinkExtractor()
        self._available = None
    
    @property
    def name(self) -> str:
        return "crawl4ai"
    
    @property
    def is_available(self) -> bool:
        """检查 Crawl4AI 是否可用"""
        if self._available is None:
            try:
                from crawl4ai import AsyncWebCrawler
                self._available = True
            except ImportError:
                self._available = False
                logger.warning("Crawl4AI 未安装，跳过此策略")
        return self._available
    
    async def crawl(self, url: str) -> StrategyResult:
        """使用 Crawl4AI 爬取页面"""
        if not self.is_available:
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error="Crawl4AI not available"
            )
        
        start_time = time.time()
        
        try:
            from crawl4ai import AsyncWebCrawler
            
            async with AsyncWebCrawler(verbose=False) as crawler:
                result = await asyncio.wait_for(
                    crawler.arun(url=url),
                    timeout=self.timeout
                )
                
                if not result.success:
                    raise Exception("Crawl4AI 爬取失败")
                
                html = result.html or ""
                content = result.markdown or result.cleaned_html or ""
                
                # 提取链接
                links = self.link_extractor.extract_links(html, url)
                
                execution_time = time.time() - start_time
                
                return StrategyResult(
                    success=True,
                    html=html,
                    content=content,
                    links=links,
                    strategy_name=self.name,
                    execution_time=execution_time
                )
                
        except asyncio.TimeoutError:
            execution_time = time.time() - start_time
            logger.error(f"Crawl4AIStrategy 超时 {url}")
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error="Timeout",
                execution_time=execution_time
            )
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"Crawl4AIStrategy 爬取失败 {url}: {e}")
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error=str(e),
                execution_time=execution_time
            )


# ============================================================================
# 浏览器渲染爬虫策略 (Playwright)
# ============================================================================

class BrowserStrategy(CrawlStrategy):
    """
    浏览器渲染爬虫策略
    使用 Playwright 完整渲染页面 (同步模式运行在线程中，避免Windows EventLoop问题)
    """
    
    def __init__(self, timeout: int = 60, scroll_count: int = 3):
        self.timeout = timeout
        self.scroll_count = scroll_count
        self.link_extractor = EnhancedLinkExtractor()
        self._available = None
    
    @property
    def name(self) -> str:
        return "browser"
    
    @property
    def is_available(self) -> bool:
        """检查 Playwright 是否可用"""
        if self._available is None:
            try:
                from playwright.sync_api import sync_playwright
                self._available = True
            except ImportError:
                self._available = False
                logger.warning("Playwright 未安装，跳过此策略")
        return self._available
    
    def _sync_crawl(self, url: str) -> StrategyResult:
        """同步执行 Playwright 爬取"""
        start_time = time.time()
        from playwright.sync_api import sync_playwright
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                
                try:
                    context = browser.new_context(
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        viewport={'width': 1920, 'height': 1080}
                    )
                    page = context.new_page()
                    page.set_default_timeout(self.timeout * 1000)
                    
                    # 导航到页面
                    try:
                        page.goto(url, wait_until='domcontentloaded', timeout=self.timeout * 1000)
                    except Exception as e:
                        logger.warning(f"页面导航超时或失败: {e}")
                        # 尝试继续，可能部分加载了
                    
                    # 等待网络空闲 (模拟)
                    time.sleep(1)
                    
                    # 滚动页面触发懒加载
                    for i in range(self.scroll_count):
                        page.evaluate('window.scrollBy(0, window.innerHeight)')
                        time.sleep(0.5)
                    
                    # 滚动回顶部
                    page.evaluate('window.scrollTo(0, 0)')
                    time.sleep(0.2)
                    
                    # 获取页面内容
                    html = page.content()
                    try:
                        content = page.evaluate('document.body.innerText')
                    except:
                        soup = BeautifulSoup(html, 'html.parser')
                        content = soup.get_text(separator='\n', strip=True)
                    
                    # 提取链接
                    links = self.link_extractor.extract_links(html, url)
                    
                    execution_time = time.time() - start_time
                    
                    return StrategyResult(
                        success=True,
                        html=html,
                        content=content,
                        links=links,
                        strategy_name=self.name,
                        execution_time=execution_time
                    )
                    
                finally:
                    browser.close()
                    
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"BrowserStrategy 爬取失败 {url}: {e}")
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error=str(e),
                execution_time=execution_time
            )

    async def crawl(self, url: str) -> StrategyResult:
        """使用 Playwright 爬取页面 (异步包装)"""
        if not self.is_available:
            return StrategyResult(
                success=False,
                html="",
                content="",
                links=[],
                strategy_name=self.name,
                error="Playwright not available"
            )
            
        # 在线程池中运行同步代码
        return await asyncio.to_thread(self._sync_crawl, url)


# ============================================================================
# 增强爬虫服务
# ============================================================================

class EnhancedCrawlerService:
    """
    增强爬虫服务
    整合多种爬虫策略，自动选择最佳策略
    """
    
    def __init__(self, min_links_threshold: int = 5):
        """
        初始化增强爬虫服务
        
        Args:
            min_links_threshold: 最小链接数阈值，低于此值会尝试下一个策略
        """
        self.min_links_threshold = min_links_threshold
        self.link_extractor = EnhancedLinkExtractor()
        
        # 按复杂度顺序初始化策略
        self.strategies: List[CrawlStrategy] = [
            SimpleStrategy(),
            Crawl4AIStrategy(),
            BrowserStrategy(),
        ]
    
    async def crawl_page(self, url: str) -> CrawlResult:
        """
        使用多策略爬取页面
        
        Args:
            url: 要爬取的URL
            
        Returns:
            CrawlResult: 爬取结果
        """
        logger.info(f"开始多策略爬取: {url}")
        
        strategies_tried = []
        link_counts = {}
        best_result: Optional[StrategyResult] = None
        
        for strategy in self.strategies:
            # 检查策略是否可用
            if not strategy.is_available:
                logger.info(f"策略 {strategy.name} 不可用，跳过")
                continue
            
            logger.info(f"尝试策略: {strategy.name}")
            strategies_tried.append(strategy.name)
            
            try:
                result = await strategy.crawl(url)
                link_counts[strategy.name] = len(result.links)
                
                if result.success:
                    logger.info(f"策略 {strategy.name} 成功，发现 {len(result.links)} 个链接")
                    
                    # 更新最佳结果
                    if best_result is None or len(result.links) > len(best_result.links):
                        best_result = result
                    
                    # 如果链接数足够，停止尝试
                    if len(result.links) >= self.min_links_threshold:
                        logger.info(f"链接数 {len(result.links)} >= 阈值 {self.min_links_threshold}，停止尝试")
                        break
                    else:
                        logger.info(f"链接数 {len(result.links)} < 阈值 {self.min_links_threshold}，继续尝试下一个策略")
                else:
                    logger.warning(f"策略 {strategy.name} 失败: {result.error}")
                    
            except Exception as e:
                logger.error(f"策略 {strategy.name} 异常: {e}")
                link_counts[strategy.name] = 0
        
        # 返回最佳结果
        if best_result and best_result.success:
            # 提取标题
            soup = BeautifulSoup(best_result.html, 'html.parser')
            title = soup.title.string if soup.title else "无标题"
            
            return CrawlResult(
                success=True,
                url=url,
                title=title,
                content=best_result.content,
                html=best_result.html,
                links=best_result.links,
                strategy_used=best_result.strategy_name,
                strategies_tried=strategies_tried,
                link_counts=link_counts
            )
        else:
            return CrawlResult(
                success=False,
                url=url,
                title="",
                content="",
                html="",
                links=[],
                strategy_used="none",
                strategies_tried=strategies_tried,
                link_counts=link_counts,
                error="所有策略都失败了"
            )
    
    async def preview_url(self, url: str) -> PreviewResult:
        """
        预览URL，返回所有发现的链接
        
        Args:
            url: 要预览的URL
            
        Returns:
            PreviewResult: 预览结果
        """
        logger.info(f"开始预览URL: {url}")
        
        # 使用多策略爬取
        crawl_result = await self.crawl_page(url)
        
        if not crawl_result.success:
            return PreviewResult(
                success=False,
                url=url,
                title="",
                content_preview="",
                content_length=0,
                links=[],
                total_links=0,
                strategy_used="none",
                strategies_tried=crawl_result.strategies_tried,
                link_counts=crawl_result.link_counts,
                error=crawl_result.error
            )
        
        # 提取链接信息
        link_infos = self.link_extractor.extract_links_with_info(
            crawl_result.html, url
        )
        
        # 内容预览
        content_preview = crawl_result.content[:500]
        if len(crawl_result.content) > 500:
            content_preview += "..."
        
        return PreviewResult(
            success=True,
            url=url,
            title=crawl_result.title,
            content_preview=content_preview,
            content_length=len(crawl_result.content),
            links=link_infos,
            total_links=len(link_infos),
            strategy_used=crawl_result.strategy_used,
            strategies_tried=crawl_result.strategies_tried,
            link_counts=crawl_result.link_counts
        )


# ============================================================================
# 便捷函数
# ============================================================================

async def enhanced_preview_url(url: str) -> PreviewResult:
    """
    便捷函数：预览URL
    
    Args:
        url: 要预览的URL
        
    Returns:
        PreviewResult: 预览结果
    """
    service = EnhancedCrawlerService()
    return await service.preview_url(url)


async def enhanced_crawl_page(url: str) -> CrawlResult:
    """
    便捷函数：爬取页面
    
    Args:
        url: 要爬取的URL
        
    Returns:
        CrawlResult: 爬取结果
    """
    service = EnhancedCrawlerService()
    return await service.crawl_page(url)
