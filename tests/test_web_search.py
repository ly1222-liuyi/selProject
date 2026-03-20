"""
网络搜索服务测试
需求: 3.3, 3.4

测试SearXNG和Tavily搜索引擎集成
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import httpx

from app.services.web_search import (
    WebSearchService,
    WebSearchResult,
    SearchProvider
)


# ============================================================================
# WebSearchResult测试
# ============================================================================

class TestWebSearchResult:
    """WebSearchResult数据类测试"""
    
    def test_create_result(self):
        """测试创建搜索结果"""
        result = WebSearchResult(
            title="测试标题",
            url="https://example.com/test",
            snippet="这是测试内容",
            score=0.8,
            domain="example.com"
        )
        
        assert result.title == "测试标题"
        assert result.url == "https://example.com/test"
        assert result.snippet == "这是测试内容"
        assert result.score == 0.8
        assert result.domain == "example.com"
    
    def test_to_dict(self):
        """测试转换为字典"""
        result = WebSearchResult(
            title="测试标题",
            url="https://example.com/test",
            snippet="这是测试内容",
            score=0.8,
            domain="example.com"
        )
        
        result_dict = result.to_dict()
        
        assert result_dict['title'] == "测试标题"
        assert result_dict['url'] == "https://example.com/test"
        assert result_dict['snippet'] == "这是测试内容"
        assert result_dict['score'] == 0.8
        assert result_dict['domain'] == "example.com"


# ============================================================================
# SearXNG搜索测试
# ============================================================================

class TestSearXNGSearch:
    """SearXNG搜索引擎测试"""
    
    @pytest.mark.asyncio
    async def test_searxng_search_success(self):
        """测试SearXNG搜索成功"""
        # 创建mock响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'results': [
                {
                    'title': '测试结果1',
                    'url': 'https://example.com/1',
                    'content': '这是测试内容1'
                },
                {
                    'title': '测试结果2',
                    'url': 'https://example.com/2',
                    'content': '这是测试内容2'
                }
            ]
        }
        
        # 创建服务
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # Mock HTTP客户端
        service.client.get = AsyncMock(return_value=mock_response)
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证结果
        assert len(results) == 2
        assert results[0].title == '测试结果1'
        assert results[0].url == 'https://example.com/1'
        assert results[0].snippet == '这是测试内容1'
        assert results[1].title == '测试结果2'
        
        # 清理
        await service.close()
    
    @pytest.mark.asyncio
    async def test_searxng_search_empty_query(self):
        """测试SearXNG空查询"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # 空查询
        results = await service.search("")
        
        # 验证返回空列表
        assert results == []
        
        await service.close()
    
    @pytest.mark.asyncio
    async def test_searxng_search_http_error(self):
        """测试SearXNG HTTP错误处理"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # Mock HTTP错误
        service.client.get = AsyncMock(side_effect=httpx.HTTPError("连接失败"))
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证返回空列表
        assert results == []
        
        await service.close()
    
    @pytest.mark.asyncio
    async def test_searxng_no_base_url(self):
        """测试SearXNG未配置基础URL"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url=None
        )
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证返回空列表
        assert results == []
        
        await service.close()


# ============================================================================
# Tavily搜索测试
# ============================================================================

class TestTavilySearch:
    """Tavily搜索引擎测试"""
    
    @pytest.mark.asyncio
    async def test_tavily_search_success(self):
        """测试Tavily搜索成功"""
        # 创建mock响应
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'results': [
                {
                    'title': '测试结果1',
                    'url': 'https://example.com/1',
                    'content': '这是测试内容1',
                    'score': 0.9
                },
                {
                    'title': '测试结果2',
                    'url': 'https://example.com/2',
                    'content': '这是测试内容2',
                    'score': 0.8
                }
            ]
        }
        
        # 创建服务
        service = WebSearchService(
            provider=SearchProvider.TAVILY,
            tavily_api_key="test-api-key"
        )
        
        # Mock HTTP客户端
        service.client.post = AsyncMock(return_value=mock_response)
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证结果
        assert len(results) == 2
        assert results[0].title == '测试结果1'
        assert results[0].url == 'https://example.com/1'
        assert results[0].snippet == '这是测试内容1'
        assert results[0].score == 0.9
        assert results[1].score == 0.8
        
        # 清理
        await service.close()
    
    @pytest.mark.asyncio
    async def test_tavily_search_no_api_key(self):
        """测试Tavily未配置API密钥"""
        service = WebSearchService(
            provider=SearchProvider.TAVILY,
            tavily_api_key=None
        )
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证返回空列表
        assert results == []
        
        await service.close()
    
    @pytest.mark.asyncio
    async def test_tavily_search_http_error(self):
        """测试Tavily HTTP错误处理"""
        service = WebSearchService(
            provider=SearchProvider.TAVILY,
            tavily_api_key="test-api-key"
        )
        
        # Mock HTTP错误
        service.client.post = AsyncMock(side_effect=httpx.HTTPError("API错误"))
        
        # 执行搜索
        results = await service.search("测试查询")
        
        # 验证返回空列表
        assert results == []
        
        await service.close()


# ============================================================================
# 结果过滤测试
# ============================================================================

class TestResultFiltering:
    """搜索结果过滤测试"""
    
    def test_filter_by_score(self):
        """测试按分数过滤"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # 创建测试结果
        results = [
            WebSearchResult("标题1", "url1", "内容1", score=0.9),
            WebSearchResult("标题2", "url2", "内容2", score=0.5),
            WebSearchResult("标题3", "url3", "内容3", score=0.3),
        ]
        
        # 过滤
        filtered = service.filter_results(results, min_score=0.6)
        
        # 验证
        assert len(filtered) == 1
        assert filtered[0].title == "标题1"
    
    def test_filter_by_domain(self):
        """测试按域名过滤"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # 创建测试结果
        results = [
            WebSearchResult("标题1", "url1", "内容1", score=0.9, domain="example.com"),
            WebSearchResult("标题2", "url2", "内容2", score=0.8, domain="test.com"),
            WebSearchResult("标题3", "url3", "内容3", score=0.7, domain="example.com"),
        ]
        
        # 过滤
        filtered = service.filter_results(results, domains=["example.com"])
        
        # 验证
        assert len(filtered) == 2
        assert all(r.domain == "example.com" for r in filtered)
    
    def test_filter_combined(self):
        """测试组合过滤"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # 创建测试结果
        results = [
            WebSearchResult("标题1", "url1", "内容1", score=0.9, domain="example.com"),
            WebSearchResult("标题2", "url2", "内容2", score=0.5, domain="example.com"),
            WebSearchResult("标题3", "url3", "内容3", score=0.8, domain="test.com"),
        ]
        
        # 过滤
        filtered = service.filter_results(
            results,
            min_score=0.6,
            domains=["example.com"]
        )
        
        # 验证
        assert len(filtered) == 1
        assert filtered[0].title == "标题1"


# ============================================================================
# 工具方法测试
# ============================================================================

class TestUtilityMethods:
    """工具方法测试"""
    
    def test_extract_domain(self):
        """测试域名提取"""
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        # 测试各种URL
        assert service._extract_domain("https://example.com/path") == "example.com"
        assert service._extract_domain("http://test.com:8080/page") == "test.com:8080"
        assert service._extract_domain("https://sub.example.com") == "sub.example.com"
        
        # 测试无效URL
        assert service._extract_domain("invalid-url") == ""
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """测试异步上下文管理器"""
        async with WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        ) as service:
            assert service is not None
            assert service.client is not None
        
        # 验证客户端已关闭
        assert service.client.is_closed


# ============================================================================
# 集成测试
# ============================================================================

class TestWebSearchIntegration:
    """网络搜索集成测试"""
    
    @pytest.mark.asyncio
    async def test_search_with_max_results(self):
        """测试限制最大结果数"""
        # 创建mock响应（10个结果）
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'results': [
                {
                    'title': f'结果{i}',
                    'url': f'https://example.com/{i}',
                    'content': f'内容{i}'
                }
                for i in range(10)
            ]
        }
        
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        service.client.get = AsyncMock(return_value=mock_response)
        
        # 限制为5个结果
        results = await service.search("测试查询", max_results=5)
        
        # 验证
        assert len(results) == 5
        
        await service.close()
    
    @pytest.mark.asyncio
    async def test_search_with_language(self):
        """测试指定语言搜索"""
        mock_response = MagicMock()
        mock_response.json.return_value = {'results': []}
        
        service = WebSearchService(
            provider=SearchProvider.SEARXNG,
            searxng_base_url="http://localhost:8080"
        )
        
        service.client.get = AsyncMock(return_value=mock_response)
        
        # 执行搜索
        await service.search("测试查询", language="en")
        
        # 验证调用参数
        call_args = service.client.get.call_args
        assert call_args[1]['params']['language'] == 'en'
        
        await service.close()
