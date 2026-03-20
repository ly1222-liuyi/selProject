"""
URL过滤服务
需求: 5.1, 5.2, 5.3, 5.4, 5.5

提供URL过滤功能，支持白名单/黑名单，通配符和正则表达式匹配
"""

import re
import fnmatch
from typing import List, Optional
from urllib.parse import urlparse


class URLFilterService:
    """
    URL过滤服务
    
    支持:
    - 白名单（include patterns）
    - 黑名单（exclude patterns）
    - 通配符匹配（*, ?）
    - 正则表达式匹配（以^开头或$结尾）
    """
    
    # 默认排除的静态资源模式
    DEFAULT_EXCLUDE_PATTERNS = [
        r'.*\.(jpg|jpeg|png|gif|bmp|ico|svg|webp)(\?.*)?$',
        r'.*\.(css|js|woff|woff2|ttf|eot|otf)(\?.*)?$',
        r'.*\.(pdf|doc|docx|xls|xlsx|ppt|pptx)(\?.*)?$',
        r'.*\.(zip|rar|7z|tar|gz|bz2)(\?.*)?$',
        r'.*\.(mp3|mp4|avi|mov|wmv|flv|wav)(\?.*)?$',
        r'.*/static/.*',
        r'.*/assets/.*',
        r'.*/images/.*',
        r'.*/img/.*',
        r'.*/fonts/.*',
        r'.*#.*',  # 带锚点的URL
    ]
    
    def __init__(
        self, 
        include_patterns: Optional[List[str]] = None, 
        exclude_patterns: Optional[List[str]] = None,
        use_default_excludes: bool = True
    ):
        """
        初始化URL过滤服务
        
        Args:
            include_patterns: 白名单模式列表
            exclude_patterns: 黑名单模式列表
            use_default_excludes: 是否使用默认排除规则
        """
        self.include_patterns = self._compile_patterns(include_patterns or [])
        
        # 合并用户排除规则和默认排除规则
        all_exclude_patterns = list(exclude_patterns or [])
        if use_default_excludes:
            all_exclude_patterns.extend(self.DEFAULT_EXCLUDE_PATTERNS)
        
        self.exclude_patterns = self._compile_patterns(all_exclude_patterns)
    
    def _compile_patterns(self, patterns: List[str]) -> List[re.Pattern]:
        """
        编译模式为正则表达式
        
        支持:
        - 通配符模式: *.jpg, /path/*/file
        - 正则表达式: ^https://example.com/.*$
        
        Args:
            patterns: 模式字符串列表
            
        Returns:
            编译后的正则表达式列表
        """
        compiled = []
        for pattern in patterns:
            if not pattern or not pattern.strip():
                continue
            
            pattern = pattern.strip()
            
            try:
                # 判断是否为正则表达式（以^开头或$结尾，或包含正则特殊字符组合）
                if pattern.startswith('^') or pattern.endswith('$') or '.*' in pattern:
                    # 直接作为正则表达式编译
                    compiled.append(re.compile(pattern, re.IGNORECASE))
                else:
                    # 将通配符模式转换为正则表达式
                    regex_pattern = self._wildcard_to_regex(pattern)
                    compiled.append(re.compile(regex_pattern, re.IGNORECASE))
            except re.error:
                # 如果编译失败，尝试转义后作为字面量匹配
                escaped = re.escape(pattern)
                compiled.append(re.compile(escaped, re.IGNORECASE))
        
        return compiled
    
    def _wildcard_to_regex(self, pattern: str) -> str:
        """
        将通配符模式转换为正则表达式
        
        Args:
            pattern: 通配符模式（支持 * 和 ?）
            
        Returns:
            正则表达式字符串
        """
        # 使用fnmatch.translate转换，但需要调整
        # fnmatch.translate会生成完整匹配的正则
        regex = fnmatch.translate(pattern)
        # 移除开头的(?s:和结尾的)\Z，使其可以部分匹配
        if regex.startswith('(?s:') and regex.endswith(r')\Z'):
            regex = regex[4:-3]
        elif regex.endswith(r'\Z'):
            regex = regex[:-2]
        return regex
    
    def should_crawl(self, url: str) -> bool:
        """
        判断URL是否应该爬取
        
        规则:
        1. 如果URL匹配任何黑名单模式，返回False
        2. 如果有白名单，URL必须匹配至少一个白名单模式
        3. 如果没有白名单，默认允许
        
        Args:
            url: 要检查的URL
            
        Returns:
            True表示应该爬取，False表示应该跳过
        """
        if not url:
            return False
        
        # 检查黑名单
        for pattern in self.exclude_patterns:
            if pattern.search(url):
                return False
        
        # 如果有白名单，必须匹配
        if self.include_patterns:
            for pattern in self.include_patterns:
                if pattern.search(url):
                    return True
            return False
        
        return True
    
    def filter_urls(self, urls: List[str]) -> List[str]:
        """
        过滤URL列表
        
        Args:
            urls: URL列表
            
        Returns:
            过滤后的URL列表
        """
        return [url for url in urls if self.should_crawl(url)]
    
    def get_skip_reason(self, url: str) -> Optional[str]:
        """
        获取URL被跳过的原因
        
        Args:
            url: 要检查的URL
            
        Returns:
            跳过原因，如果不应该跳过则返回None
        """
        if not url:
            return "空URL"
        
        # 检查黑名单
        for pattern in self.exclude_patterns:
            if pattern.search(url):
                return f"匹配黑名单规则: {pattern.pattern}"
        
        # 检查白名单
        if self.include_patterns:
            matched = False
            for pattern in self.include_patterns:
                if pattern.search(url):
                    matched = True
                    break
            if not matched:
                return "不匹配任何白名单规则"
        
        return None
    
    @staticmethod
    def is_same_domain(url1: str, url2: str) -> bool:
        """
        检查两个URL是否属于同一域名
        
        Args:
            url1: 第一个URL
            url2: 第二个URL
            
        Returns:
            True表示同一域名
        """
        try:
            parsed1 = urlparse(url1)
            parsed2 = urlparse(url2)
            return parsed1.netloc == parsed2.netloc
        except:
            return False
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        检查URL是否有效
        
        Args:
            url: 要检查的URL
            
        Returns:
            True表示有效
        """
        if not url:
            return False
        
        try:
            parsed = urlparse(url)
            return bool(parsed.scheme and parsed.netloc)
        except:
            return False
    
    @staticmethod
    def normalize_url(url: str) -> str:
        """
        标准化URL
        
        - 移除末尾斜杠
        - 移除锚点
        - 转换为小写域名
        
        Args:
            url: 原始URL
            
        Returns:
            标准化后的URL
        """
        if not url:
            return url
        
        try:
            parsed = urlparse(url)
            # 移除锚点
            normalized = f"{parsed.scheme}://{parsed.netloc.lower()}{parsed.path}"
            if parsed.query:
                normalized += f"?{parsed.query}"
            # 移除末尾斜杠（除非是根路径）
            if normalized.endswith('/') and len(parsed.path) > 1:
                normalized = normalized[:-1]
            return normalized
        except:
            return url
