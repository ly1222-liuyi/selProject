"""
智能正文提取器
用于从网页中智能提取正文内容，过滤导航、广告、页脚等无关内容
"""

import re
import logging
from typing import Optional, Tuple
from bs4 import BeautifulSoup, NavigableString, Tag
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ExtractionResult:
    """提取结果"""
    title: str
    content: str
    publish_date: Optional[str] = None
    author: Optional[str] = None
    summary: Optional[str] = None


class SmartContentExtractor:
    """
    智能正文提取器
    
    使用多种策略提取网页正文：
    1. 基于常见正文容器选择器
    2. 基于文本密度分析
    3. 基于标签权重评分
    """
    
    # 常见的正文容器选择器（按优先级排序）
    CONTENT_SELECTORS = [
        # 文章内容
        'article', '.article', '#article',
        '.article-content', '#article-content',
        '.article-body', '#article-body',
        '.post-content', '#post-content',
        '.entry-content', '#entry-content',
        '.content-body', '#content-body',
        
        # 正文区域
        '.main-content', '#main-content',
        '.page-content', '#page-content',
        '.text-content', '#text-content',
        '.body-content', '#body-content',
        
        # 中文网站常见
        '.news-content', '#news-content',
        '.news_content', '#news_content',
        '.detail-content', '#detail-content',
        '.detail_content', '#detail_content',
        '.content', '#content',
        '.main', '#main',
        '.text', '#text',
        '.nr', '#nr',  # 内容
        '.zhengwen', '#zhengwen',  # 正文
        '.article_content',
        '.news_txt',
        '.TRS_Editor',  # 常见CMS
        '.wp_articlecontent',  # WordPress
        
        # 通用
        'main', '[role="main"]',
        '.container .content',
    ]
    
    # 需要移除的标签/类名
    NOISE_SELECTORS = [
        # 导航
        'nav', 'header', 'footer',
        '.nav', '.navigation', '.menu',
        '.header', '.footer', '.sidebar',
        '#nav', '#navigation', '#menu',
        '#header', '#footer', '#sidebar',
        
        # 广告
        '.ad', '.ads', '.advertisement',
        '#ad', '#ads', '.advert',
        '[class*="ad-"]', '[id*="ad-"]',
        
        # 评论
        '.comment', '.comments', '#comments',
        '.discuss', '.reply',
        
        # 分享/社交
        '.share', '.social', '.sns',
        '.weixin', '.weibo',
        
        # 相关推荐
        '.related', '.recommend', '.hot',
        '.more-news', '.other-news',
        
        # 版权/声明
        '.copyright', '.disclaimer',
        '.statement', '.notice',
        
        # 面包屑
        '.breadcrumb', '.crumb', '.path',
        
        # 分页
        '.pagination', '.pager', '.page-nav',
        
        # 脚本/样式
        'script', 'style', 'noscript',
        'iframe', 'embed', 'object',
        
        # 隐藏元素
        '[style*="display:none"]',
        '[style*="display: none"]',
        '.hidden', '.hide',
    ]
    
    # 标题选择器
    TITLE_SELECTORS = [
        'h1', '.title', '#title',
        '.article-title', '.news-title',
        '.post-title', '.entry-title',
        '.page-title', '.content-title',
    ]
    
    def __init__(self, min_content_length: int = 100):
        """
        初始化提取器
        
        Args:
            min_content_length: 最小正文长度，低于此值认为提取失败
        """
        self.min_content_length = min_content_length
    
    def extract(self, html: str, url: str = "") -> ExtractionResult:
        """
        从HTML中提取正文内容
        
        Args:
            html: HTML内容
            url: 页面URL（用于日志）
            
        Returns:
            ExtractionResult: 提取结果
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 1. 提取标题
            title = self._extract_title(soup)
            
            # 2. 移除噪音元素
            self._remove_noise(soup)
            
            # 3. 尝试多种策略提取正文
            content = self._extract_by_selectors(soup)
            
            if not content or len(content) < self.min_content_length:
                content = self._extract_by_density(soup)
            
            if not content or len(content) < self.min_content_length:
                content = self._extract_fallback(soup)
            
            # 4. 清理正文
            content = self._clean_content(content)
            
            # 5. 提取发布日期
            publish_date = self._extract_publish_date(soup, html)
            
            logger.debug(f"智能提取完成: {url}, 标题长度={len(title)}, 正文长度={len(content)}")
            
            return ExtractionResult(
                title=title,
                content=content,
                publish_date=publish_date
            )
            
        except Exception as e:
            logger.error(f"智能提取失败 {url}: {e}")
            return ExtractionResult(title="", content="")
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取标题"""
        # 优先从title标签提取
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
            # 移除网站名称后缀
            for sep in [' - ', ' | ', ' _ ', ' – ', '—', '｜']:
                if sep in title:
                    title = title.split(sep)[0].strip()
            if title:
                return title
        
        # 尝试从常见标题选择器提取
        for selector in self.TITLE_SELECTORS:
            try:
                elem = soup.select_one(selector)
                if elem:
                    title = elem.get_text(strip=True)
                    if title and len(title) > 5:
                        return title
            except:
                continue
        
        return ""
    
    def _remove_noise(self, soup: BeautifulSoup) -> None:
        """移除噪音元素"""
        for selector in self.NOISE_SELECTORS:
            try:
                for elem in soup.select(selector):
                    elem.decompose()
            except:
                continue
    
    def _extract_by_selectors(self, soup: BeautifulSoup) -> str:
        """基于选择器提取正文"""
        for selector in self.CONTENT_SELECTORS:
            try:
                elem = soup.select_one(selector)
                if elem:
                    text = self._get_clean_text(elem)
                    if len(text) >= self.min_content_length:
                        return text
            except:
                continue
        return ""
    
    def _extract_by_density(self, soup: BeautifulSoup) -> str:
        """基于文本密度提取正文"""
        best_elem = None
        best_score = 0
        
        # 遍历所有块级元素
        for elem in soup.find_all(['div', 'section', 'article', 'main', 'td']):
            score = self._calculate_density_score(elem)
            if score > best_score:
                best_score = score
                best_elem = elem
        
        if best_elem:
            return self._get_clean_text(best_elem)
        return ""
    
    def _calculate_density_score(self, elem: Tag) -> float:
        """
        计算元素的文本密度得分
        
        得分 = 文本长度 * 文本密度 * 段落数权重
        """
        if not elem:
            return 0
        
        text = elem.get_text(strip=True)
        text_len = len(text)
        
        if text_len < self.min_content_length:
            return 0
        
        # 计算HTML长度
        html_len = len(str(elem))
        if html_len == 0:
            return 0
        
        # 文本密度
        density = text_len / html_len
        
        # 段落数（p标签数量）
        p_count = len(elem.find_all('p'))
        p_weight = min(p_count * 0.1 + 1, 2)  # 最多2倍加成
        
        # 链接密度惩罚
        links = elem.find_all('a')
        link_text_len = sum(len(a.get_text(strip=True)) for a in links)
        link_ratio = link_text_len / text_len if text_len > 0 else 0
        link_penalty = max(0.5, 1 - link_ratio)  # 链接文本占比越高，惩罚越大
        
        return text_len * density * p_weight * link_penalty
    
    def _extract_fallback(self, soup: BeautifulSoup) -> str:
        """兜底提取：获取body中的所有文本"""
        body = soup.find('body')
        if body:
            return self._get_clean_text(body)
        return soup.get_text(separator='\n', strip=True)
    
    def _get_clean_text(self, elem: Tag) -> str:
        """从元素中获取清理后的文本"""
        if not elem:
            return ""
        
        # 获取文本，用换行分隔
        lines = []
        for child in elem.descendants:
            if isinstance(child, NavigableString):
                text = str(child).strip()
                if text:
                    lines.append(text)
            elif isinstance(child, Tag) and child.name in ['p', 'br', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']:
                lines.append('\n')
        
        text = ' '.join(lines)
        
        # 清理多余空白
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        return text.strip()
    
    def _clean_content(self, content: str) -> str:
        """清理正文内容"""
        if not content:
            return ""
        
        # 移除多余空白
        content = re.sub(r'[ \t]+', ' ', content)
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # 移除行首行尾空白
        lines = [line.strip() for line in content.split('\n')]
        
        # 过滤导航菜单类的短行
        filtered_lines = self._filter_navigation_lines(lines)
        content = '\n'.join(filtered_lines)
        
        # 移除常见的无意义文本
        noise_patterns = [
            r'点击.*?查看.*?详情',
            r'阅读.*?原文',
            r'分享到.*?微信',
            r'扫.*?二维码',
            r'关注.*?公众号',
            r'版权所有.*?保留',
            r'Copyright.*?reserved',
            r'ICP备.*?号',
            r'网站地图',
            r'联系我们',
            r'友情链接',
        ]
        
        for pattern in noise_patterns:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE)
        
        return content.strip()
    
    def _filter_navigation_lines(self, lines: list) -> list:
        """
        过滤导航菜单类的短行
        
        导航菜单特征：
        1. 连续多个短行（每行<10个字符）
        2. 常见的导航词汇
        """
        if not lines:
            return lines
        
        # 常见的导航/菜单词汇（精确匹配）
        nav_keywords = {
            '首页', '本站首页', '网站首页', '返回首页', '河大首页',
            '部门概况', '部门简介', '机构设置', '组织机构',
            '主要职责', '工作职责', '职能职责',
            '发展历程', '历史沿革',
            '联系我们', '联系方式', '在线留言',
            '通知公告', '通知/公告', '公告通知', '通知/动态',
            '校园网络', '网络服务', '网络安全', '网络报修',
            '上网认证', '认证服务', 'WEBVPN', 'VPN服务',
            '服务器业务', '服务器托管', '主机托管',
            '网络及域名', '域名服务', '域名申请',
            '网站服务', '网站建设', '网站群',
            '信息服务', '信息化服务', '信息化流程',
            '数据交换', '数据服务', '数据中心',
            '企业微信', '微信服务',
            '临时下网', '下网申请', '临时上网',
            '培训/推广', '培训推广', '技术培训',
            '云桌面计算', '云计算', '云服务',
            '高性能计算', '平台介绍', '业务申请', '科研成果', '使用帮助',
            '规章制度', '服务指南', '密码问题', '密码找回',
            '邮件系统', '后台管理',
            '更多', '查看更多', '了解更多',
            '登录', '注册', '退出',
            '搜索', '站内搜索',
            '设为首页', '加入收藏', '收藏本站',
            '打印', '关闭', '返回',
            '上一篇', '下一篇', '上一页', '下一页',
            '相关文章', '相关链接', '友情链接',
            '版权所有', '技术支持', '备案号',
        }
        
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i].strip()
            
            # 空行保留（用于段落分隔）
            if not line:
                result.append(line)
                i += 1
                continue
            
            # 检查是否是导航关键词
            if line in nav_keywords:
                i += 1
                continue
            
            # 检查是否是连续的短行（可能是导航菜单）
            # 如果当前行很短（<8字符），检查是否是连续短行的一部分
            if len(line) < 8:
                # 向前向后看，检查是否有连续的短行
                short_line_count = 1
                
                # 向后检查
                j = i + 1
                while j < len(lines) and j < i + 10:
                    next_line = lines[j].strip()
                    if not next_line:
                        j += 1
                        continue
                    if len(next_line) < 8:
                        short_line_count += 1
                        j += 1
                    else:
                        break
                
                # 如果连续有3个以上的短行，认为是导航菜单，跳过
                if short_line_count >= 3:
                    # 跳过这些连续的短行
                    skip_count = 0
                    while i < len(lines) and skip_count < short_line_count + 5:
                        current = lines[i].strip()
                        if current and len(current) >= 15:  # 遇到较长的行，停止跳过
                            break
                        i += 1
                        skip_count += 1
                    continue
            
            # 正常行，保留
            result.append(line)
            i += 1
        
        return result
    
    def _extract_publish_date(self, soup: BeautifulSoup, html: str) -> Optional[str]:
        """提取发布日期"""
        # 常见的日期选择器
        date_selectors = [
            'meta[name="publishdate"]',
            'meta[name="publish_date"]',
            'meta[property="article:published_time"]',
            '.publish-date', '.pubdate', '.post-date',
            '.date', '.time', '.datetime',
            '.fabu_time', '.fb_time', '.publish_time',
            'time[datetime]',
        ]
        
        for selector in date_selectors:
            try:
                elem = soup.select_one(selector)
                if elem:
                    if elem.name == 'meta':
                        return elem.get('content', '')
                    elif elem.name == 'time':
                        return elem.get('datetime', '') or elem.get_text(strip=True)
                    else:
                        return elem.get_text(strip=True)
            except:
                continue
        
        # 从文本中提取日期
        date_patterns = [
            r'发布(?:时间|日期)[：:]\s*(\d{4}[-/年]\d{1,2}[-/月]\d{1,2}日?(?:\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)?)',
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2}(?:\s+\d{1,2}:\d{1,2}(?::\d{1,2})?)?)',
            r'(\d{4}年\d{1,2}月\d{1,2}日)',
        ]
        
        text = soup.get_text()[:2000]  # 只搜索前2000字符
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return None


# 便捷函数
def extract_main_content(html: str, url: str = "") -> Tuple[str, str]:
    """
    提取网页正文的便捷函数
    
    Args:
        html: HTML内容
        url: 页面URL
        
    Returns:
        Tuple[str, str]: (标题, 正文内容)
    """
    extractor = SmartContentExtractor()
    result = extractor.extract(html, url)
    return result.title, result.content
