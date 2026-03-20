"""
URL过滤服务属性测试
Property 5: URL过滤规则正确性
Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5

测试URL过滤服务的正确性，包括白名单、黑名单、通配符和正则表达式匹配
"""

import pytest
from hypothesis import given, strategies as st, settings, assume

from app.services.url_filter import URLFilterService


# URL生成策略
@st.composite
def valid_urls(draw):
    """生成有效的URL"""
    scheme = draw(st.sampled_from(['http', 'https']))
    domain = draw(st.from_regex(r'[a-z]{3,10}\.[a-z]{2,4}', fullmatch=True))
    path = draw(st.from_regex(r'(/[a-z0-9-]{1,10}){0,3}', fullmatch=True))
    return f"{scheme}://{domain}{path}"


@st.composite
def static_resource_urls(draw):
    """生成静态资源URL"""
    scheme = draw(st.sampled_from(['http', 'https']))
    domain = draw(st.from_regex(r'[a-z]{3,10}\.[a-z]{2,4}', fullmatch=True))
    ext = draw(st.sampled_from(['jpg', 'png', 'gif', 'css', 'js', 'pdf', 'zip']))
    filename = draw(st.from_regex(r'[a-z]{3,10}', fullmatch=True))
    return f"{scheme}://{domain}/{filename}.{ext}"


class TestURLFilterProperty:
    """URL过滤属性测试"""
    
    @given(url=valid_urls())
    @settings(max_examples=100)
    def test_blacklist_excludes_matching_urls(self, url: str):
        """
        Property 5.2: 黑名单过滤
        For any URL matching a blacklist pattern, should_crawl returns False
        """
        # 使用URL的域名作为黑名单
        from urllib.parse import urlparse
        parsed = urlparse(url)
        blacklist = [f"*{parsed.netloc}*"]
        
        filter_service = URLFilterService(
            exclude_patterns=blacklist,
            use_default_excludes=False
        )
        
        # 匹配黑名单的URL应该被排除
        assert filter_service.should_crawl(url) == False
    
    @given(url=valid_urls())
    @settings(max_examples=100)
    def test_whitelist_only_allows_matching_urls(self, url: str):
        """
        Property 5.1: 白名单过滤
        For any URL, if whitelist exists, only matching URLs are allowed
        """
        from urllib.parse import urlparse
        parsed = urlparse(url)
        
        # 使用不匹配的白名单
        whitelist = ["*nonexistent-domain.com*"]
        filter_service = URLFilterService(
            include_patterns=whitelist,
            use_default_excludes=False
        )
        
        # 不匹配白名单的URL应该被排除
        assert filter_service.should_crawl(url) == False
        
        # 使用匹配的白名单
        whitelist_match = [f"*{parsed.netloc}*"]
        filter_service_match = URLFilterService(
            include_patterns=whitelist_match,
            use_default_excludes=False
        )
        
        # 匹配白名单的URL应该被允许
        assert filter_service_match.should_crawl(url) == True
    
    @given(url=static_resource_urls())
    @settings(max_examples=100)
    def test_default_excludes_static_resources(self, url: str):
        """
        Property 5.5: 默认排除静态资源
        For any static resource URL, default filter should exclude it
        """
        filter_service = URLFilterService(use_default_excludes=True)
        
        # 静态资源应该被默认排除
        assert filter_service.should_crawl(url) == False
    
    @given(url=valid_urls())
    @settings(max_examples=100)
    def test_no_patterns_allows_all(self, url: str):
        """
        Property: 无过滤规则时允许所有URL
        For any URL, if no patterns are set, should_crawl returns True
        """
        filter_service = URLFilterService(
            include_patterns=[],
            exclude_patterns=[],
            use_default_excludes=False
        )
        
        assert filter_service.should_crawl(url) == True
    
    @given(urls=st.lists(valid_urls(), min_size=1, max_size=10))
    @settings(max_examples=50)
    def test_filter_urls_consistency(self, urls: list):
        """
        Property: filter_urls与should_crawl一致性
        For any URL list, filter_urls result equals individual should_crawl results
        """
        filter_service = URLFilterService(use_default_excludes=False)
        
        filtered = filter_service.filter_urls(urls)
        expected = [url for url in urls if filter_service.should_crawl(url)]
        
        assert filtered == expected
    
    def test_wildcard_pattern_matching(self):
        """
        Property 5.3: 通配符匹配
        Test wildcard patterns work correctly
        """
        filter_service = URLFilterService(
            include_patterns=["*.example.com/*"],
            use_default_excludes=False
        )
        
        # 应该匹配
        assert filter_service.should_crawl("https://www.example.com/page") == True
        assert filter_service.should_crawl("http://sub.example.com/path/to/page") == True
        
        # 不应该匹配
        assert filter_service.should_crawl("https://other.com/page") == False
    
    def test_regex_pattern_matching(self):
        """
        Property 5.3: 正则表达式匹配
        Test regex patterns work correctly
        """
        filter_service = URLFilterService(
            include_patterns=[r"^https://example\.com/news/.*$"],
            use_default_excludes=False
        )
        
        # 应该匹配
        assert filter_service.should_crawl("https://example.com/news/article1") == True
        assert filter_service.should_crawl("https://example.com/news/2024/01/post") == True
        
        # 不应该匹配
        assert filter_service.should_crawl("https://example.com/blog/article1") == False
        assert filter_service.should_crawl("http://example.com/news/article1") == False
    
    def test_blacklist_takes_precedence(self):
        """
        Property 5.4: 黑名单优先于白名单
        If URL matches both whitelist and blacklist, it should be excluded
        """
        filter_service = URLFilterService(
            include_patterns=["*example.com*"],
            exclude_patterns=["*example.com/admin*"],
            use_default_excludes=False
        )
        
        # 匹配白名单但不匹配黑名单
        assert filter_service.should_crawl("https://example.com/page") == True
        
        # 同时匹配白名单和黑名单，应该被排除
        assert filter_service.should_crawl("https://example.com/admin/settings") == False
    
    def test_empty_url_rejected(self):
        """
        Property: 空URL应该被拒绝
        """
        filter_service = URLFilterService(use_default_excludes=False)
        
        assert filter_service.should_crawl("") == False
        assert filter_service.should_crawl(None) == False
    
    def test_get_skip_reason(self):
        """
        Property: 获取跳过原因
        """
        filter_service = URLFilterService(
            exclude_patterns=["*.jpg"],
            use_default_excludes=False
        )
        
        # 被黑名单排除
        reason = filter_service.get_skip_reason("https://example.com/image.jpg")
        assert reason is not None
        assert "黑名单" in reason
        
        # 不被排除
        reason = filter_service.get_skip_reason("https://example.com/page")
        assert reason is None


class TestURLFilterUtilities:
    """URL过滤工具方法测试"""
    
    @given(url=valid_urls())
    @settings(max_examples=50)
    def test_is_valid_url(self, url: str):
        """测试URL有效性检查"""
        assert URLFilterService.is_valid_url(url) == True
    
    def test_is_valid_url_invalid_cases(self):
        """测试无效URL"""
        assert URLFilterService.is_valid_url("") == False
        assert URLFilterService.is_valid_url(None) == False
        assert URLFilterService.is_valid_url("not-a-url") == False
        assert URLFilterService.is_valid_url("ftp://example.com") == True  # 有scheme和netloc
    
    def test_is_same_domain(self):
        """测试同域名检查"""
        assert URLFilterService.is_same_domain(
            "https://example.com/page1",
            "https://example.com/page2"
        ) == True
        
        assert URLFilterService.is_same_domain(
            "https://example.com/page",
            "https://other.com/page"
        ) == False
        
        assert URLFilterService.is_same_domain(
            "http://example.com/page",
            "https://example.com/page"
        ) == True  # 同域名，不同协议
    
    def test_normalize_url(self):
        """测试URL标准化"""
        # 移除末尾斜杠
        assert URLFilterService.normalize_url("https://example.com/page/") == "https://example.com/page"
        
        # 保留根路径斜杠
        assert URLFilterService.normalize_url("https://example.com/") == "https://example.com/"
        
        # 移除锚点
        normalized = URLFilterService.normalize_url("https://example.com/page#section")
        assert "#" not in normalized
        
        # 保留查询参数
        assert "query=1" in URLFilterService.normalize_url("https://example.com/page?query=1")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
