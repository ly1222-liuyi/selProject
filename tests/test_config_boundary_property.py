"""
配置边界值属性测试
Property 9: 配置边界值验证
Validates: Requirements 2.1, 3.1, 11.1, 11.3

测试配置参数的边界值验证
"""

import pytest
from hypothesis import given, strategies as st, settings
from pydantic import ValidationError

from app.schemas.crawler_management import CreateTaskRequest, UpdateTaskRequest, GlobalConfigRequest


class TestConfigBoundaryProperty:
    """配置边界值属性测试"""
    
    # ==================== max_depth 边界测试 ====================
    
    @given(depth=st.integers(min_value=1, max_value=10))
    @settings(max_examples=50)
    def test_valid_max_depth(self, depth: int):
        """
        Property 9: 有效深度范围
        For any depth in [1, 10], validation should pass
        """
        request = CreateTaskRequest(
            name="test_task",
            target_url="https://example.com",
            max_depth=depth
        )
        assert request.max_depth == depth
    
    @given(depth=st.integers(max_value=0))
    @settings(max_examples=20)
    def test_invalid_max_depth_too_low(self, depth: int):
        """
        Property 9: 深度过低应被拒绝
        For any depth < 1, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                max_depth=depth
            )
    
    @given(depth=st.integers(min_value=11))
    @settings(max_examples=20)
    def test_invalid_max_depth_too_high(self, depth: int):
        """
        Property 9: 深度过高应被拒绝
        For any depth > 10, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                max_depth=depth
            )
    
    # ==================== max_pages 边界测试 ====================
    
    @given(pages=st.integers(min_value=1, max_value=1000))
    @settings(max_examples=50)
    def test_valid_max_pages(self, pages: int):
        """
        Property 9: 有效页面数范围
        For any pages in [1, 1000], validation should pass
        """
        request = CreateTaskRequest(
            name="test_task",
            target_url="https://example.com",
            max_pages=pages
        )
        assert request.max_pages == pages
    
    @given(pages=st.integers(max_value=0))
    @settings(max_examples=20)
    def test_invalid_max_pages_too_low(self, pages: int):
        """
        Property 9: 页面数过低应被拒绝
        For any pages < 1, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                max_pages=pages
            )
    
    @given(pages=st.integers(min_value=1001))
    @settings(max_examples=20)
    def test_invalid_max_pages_too_high(self, pages: int):
        """
        Property 9: 页面数过高应被拒绝
        For any pages > 1000, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                max_pages=pages
            )
    
    # ==================== request_interval 边界测试 ====================
    
    @given(interval=st.integers(min_value=100, max_value=10000))
    @settings(max_examples=50)
    def test_valid_request_interval(self, interval: int):
        """
        Property 9: 有效请求间隔范围
        For any interval in [100, 10000], validation should pass
        """
        request = CreateTaskRequest(
            name="test_task",
            target_url="https://example.com",
            request_interval=interval
        )
        assert request.request_interval == interval
    
    @given(interval=st.integers(max_value=99))
    @settings(max_examples=20)
    def test_invalid_request_interval_too_low(self, interval: int):
        """
        Property 9: 请求间隔过低应被拒绝
        For any interval < 100, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                request_interval=interval
            )
    
    @given(interval=st.integers(min_value=10001))
    @settings(max_examples=20)
    def test_invalid_request_interval_too_high(self, interval: int):
        """
        Property 9: 请求间隔过高应被拒绝
        For any interval > 10000, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                request_interval=interval
            )
    
    # ==================== concurrent_requests 边界测试 ====================
    
    @given(concurrent=st.integers(min_value=1, max_value=10))
    @settings(max_examples=30)
    def test_valid_concurrent_requests(self, concurrent: int):
        """
        Property 9: 有效并发数范围
        For any concurrent in [1, 10], validation should pass
        """
        request = CreateTaskRequest(
            name="test_task",
            target_url="https://example.com",
            concurrent_requests=concurrent
        )
        assert request.concurrent_requests == concurrent
    
    @given(concurrent=st.integers(max_value=0))
    @settings(max_examples=20)
    def test_invalid_concurrent_requests_too_low(self, concurrent: int):
        """
        Property 9: 并发数过低应被拒绝
        For any concurrent < 1, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                concurrent_requests=concurrent
            )
    
    @given(concurrent=st.integers(min_value=11))
    @settings(max_examples=20)
    def test_invalid_concurrent_requests_too_high(self, concurrent: int):
        """
        Property 9: 并发数过高应被拒绝
        For any concurrent > 10, validation should fail
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                concurrent_requests=concurrent
            )
    
    # ==================== crawl_mode 验证测试 ====================
    
    def test_valid_crawl_modes(self):
        """
        Property: 有效爬取模式
        Only 'single' and 'recursive' should be valid
        """
        for mode in ['single', 'recursive']:
            request = CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                crawl_mode=mode
            )
            assert request.crawl_mode == mode
    
    def test_invalid_crawl_mode(self):
        """
        Property: 无效爬取模式应被拒绝
        """
        with pytest.raises(ValidationError):
            CreateTaskRequest(
                name="test_task",
                target_url="https://example.com",
                crawl_mode="invalid"
            )
    
    # ==================== 默认值测试 ====================
    
    def test_default_values(self):
        """
        Property: 默认值正确
        Default values should match requirements
        """
        request = CreateTaskRequest(
            name="test_task",
            target_url="https://example.com"
        )
        
        assert request.crawl_mode == "recursive"
        assert request.max_depth == 3
        assert request.max_pages == 50
        assert request.request_interval == 1000
        assert request.concurrent_requests == 1
    
    # ==================== 全局配置边界测试 ====================
    
    @given(
        depth=st.integers(min_value=1, max_value=10),
        pages=st.integers(min_value=1, max_value=1000),
        interval=st.integers(min_value=100, max_value=10000),
        concurrent=st.integers(min_value=1, max_value=10)
    )
    @settings(max_examples=50)
    def test_valid_global_config(self, depth: int, pages: int, interval: int, concurrent: int):
        """
        Property 9: 全局配置边界值
        All config values within valid ranges should pass
        """
        config = GlobalConfigRequest(
            default_max_depth=depth,
            default_max_pages=pages,
            default_request_interval=interval,
            default_concurrent_requests=concurrent
        )
        
        assert config.default_max_depth == depth
        assert config.default_max_pages == pages
        assert config.default_request_interval == interval
        assert config.default_concurrent_requests == concurrent


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
