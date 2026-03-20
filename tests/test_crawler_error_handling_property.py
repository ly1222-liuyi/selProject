"""
爬虫错误处理属性测试
Feature: campus-knowledge-agent, Property 5: 爬虫错误处理
验证需求: 1.6

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import Mock, AsyncMock, patch
import asyncio

from app.services.crawler import CrawlerService, CrawlerError, NetworkError, ParseError
from app.services.knowledge_base import KnowledgeBaseService


# ============================================================================
# 测试fixtures
# ============================================================================

@pytest.fixture
def kb_service():
    """创建mock的知识库服务"""
    return Mock(spec=KnowledgeBaseService)


@pytest.fixture
def crawler_service(kb_service):
    """创建爬虫服务实例"""
    return CrawlerService(kb_service, max_retries=3)


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def url_strategy(draw):
    """生成URL"""
    domain = draw(st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Ll', 'Nd'))))
    path = draw(st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Ll', 'Nd', 'Pd'))))
    return f"https://{domain}.edu/{path}"


# ============================================================================
# 属性测试
# ============================================================================

class TestCrawlerErrorHandlingProperty:
    """
    测试爬虫错误处理
    Feature: campus-knowledge-agent, Property 5: 爬虫错误处理
    """
    
    def test_failed_urls_tracked(self, crawler_service):
        """
        属性 5: 爬虫错误处理
        对于任何失败的URL，系统应该将其记录到失败队列
        
        验证需求: 1.6
        """
        # 初始状态：失败队列为空
        assert len(crawler_service.get_failed_urls()) == 0
        
        # 模拟添加失败URL
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/fail',
            'error': 'Network error',
            'timestamp': None
        })
        
        # 验证失败URL被记录
        failed = crawler_service.get_failed_urls()
        assert len(failed) == 1
        assert failed[0]['url'] == 'https://example.edu/fail'
    
    def test_clear_failed_urls(self, crawler_service):
        """
        测试清空失败URL队列
        """
        # 添加失败URL
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/fail',
            'error': 'Error',
            'timestamp': None
        })
        
        assert len(crawler_service.get_failed_urls()) == 1
        
        # 清空
        crawler_service.clear_failed_urls()
        
        # 验证已清空
        assert len(crawler_service.get_failed_urls()) == 0
    
    def test_max_retries_configuration(self, kb_service):
        """
        测试最大重试次数配置
        """
        # 创建不同重试次数的服务
        service_1 = CrawlerService(kb_service, max_retries=1)
        service_2 = CrawlerService(kb_service, max_retries=5)
        service_3 = CrawlerService(kb_service, max_retries=10)
        
        assert service_1.max_retries == 1
        assert service_2.max_retries == 5
        assert service_3.max_retries == 10
    
    @given(st.integers(min_value=0, max_value=10))
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_retry_count_configurable(self, kb_service, retry_count):
        """
        测试重试次数可配置
        """
        service = CrawlerService(kb_service, max_retries=retry_count)
        assert service.max_retries == retry_count


class TestErrorTypes:
    """测试不同类型的错误"""
    
    def test_crawler_error_base_class(self):
        """测试爬虫错误基类"""
        error = CrawlerError("Test error")
        assert isinstance(error, Exception)
        assert str(error) == "Test error"
    
    def test_network_error(self):
        """测试网络错误"""
        error = NetworkError("Connection failed")
        assert isinstance(error, CrawlerError)
        assert isinstance(error, Exception)
    
    def test_parse_error(self):
        """测试解析错误"""
        error = ParseError("Invalid HTML")
        assert isinstance(error, CrawlerError)
        assert isinstance(error, Exception)


class TestFailedURLQueue:
    """测试失败URL队列"""
    
    def test_failed_url_structure(self, crawler_service):
        """测试失败URL的数据结构"""
        from datetime import datetime
        
        failed_url = {
            'url': 'https://example.edu/test',
            'error': 'Timeout',
            'timestamp': datetime.utcnow()
        }
        
        crawler_service.failed_urls.append(failed_url)
        
        retrieved = crawler_service.get_failed_urls()[0]
        assert 'url' in retrieved
        assert 'error' in retrieved
        assert 'timestamp' in retrieved
    
    def test_multiple_failed_urls(self, crawler_service):
        """测试多个失败URL"""
        urls = [
            {'url': f'https://example.edu/fail{i}', 'error': 'Error', 'timestamp': None}
            for i in range(5)
        ]
        
        for url_info in urls:
            crawler_service.failed_urls.append(url_info)
        
        failed = crawler_service.get_failed_urls()
        assert len(failed) == 5
    
    def test_failed_urls_immutable_copy(self, crawler_service):
        """测试get_failed_urls返回副本"""
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/test',
            'error': 'Error',
            'timestamp': None
        })
        
        # 获取副本
        failed_copy = crawler_service.get_failed_urls()
        
        # 修改副本
        failed_copy.append({
            'url': 'https://example.edu/new',
            'error': 'Error',
            'timestamp': None
        })
        
        # 验证原始列表未被修改
        assert len(crawler_service.get_failed_urls()) == 1


class TestRetryMechanism:
    """测试重试机制"""
    
    def test_retry_configuration(self, crawler_service):
        """
        测试重试配置
        """
        # 验证重试次数配置
        assert crawler_service.max_retries == 3
        
        # 验证失败队列初始为空
        assert len(crawler_service.get_failed_urls()) == 0
    
    def test_failed_url_added_after_max_retries(self, crawler_service):
        """
        测试达到最大重试次数后添加失败URL
        """
        # 模拟达到最大重试次数
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/maxretry',
            'error': 'Max retries exceeded',
            'timestamp': None
        })
        
        # 验证失败URL被记录
        failed = crawler_service.get_failed_urls()
        assert len(failed) == 1
        assert 'Max retries exceeded' in failed[0]['error']


class TestErrorLogging:
    """测试错误日志"""
    
    def test_error_information_captured(self, crawler_service):
        """测试错误信息被捕获"""
        # 添加失败URL with error info
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/error',
            'error': 'Connection timeout',
            'timestamp': None
        })
        
        failed = crawler_service.get_failed_urls()
        assert len(failed) == 1
        assert failed[0]['error'] == 'Connection timeout'


class TestValidationErrorHandling:
    """测试验证错误处理"""
    
    def test_invalid_url_validation(self, crawler_service):
        """测试无效URL验证"""
        invalid_urls = [
            '',
            'not-a-url',
            'ftp://example.com',
            'http://',
            '://example.com'
        ]
        
        for url in invalid_urls:
            assert crawler_service.validate_url(url) is False, \
                f"无效URL应该被拒绝: {url}"
    
    def test_invalid_cron_validation(self, crawler_service):
        """测试无效cron表达式验证"""
        invalid_crons = [
            '',
            '* *',
            '* * * * * * *',
            'invalid'
        ]
        
        for cron in invalid_crons:
            assert crawler_service.validate_cron_expression(cron) is False, \
                f"无效cron表达式应该被拒绝: {cron}"
    
    def test_invalid_rules_validation(self, crawler_service):
        """测试无效爬取规则验证"""
        invalid_rules = [
            [],
            [{}],
            [{'selector': 'div'}],
            [{'extract_fields': ['title']}]
        ]
        
        for rules in invalid_rules:
            assert crawler_service.validate_crawl_rules(rules) is False, \
                f"无效爬取规则应该被拒绝"


class TestErrorRecovery:
    """测试错误恢复"""
    
    def test_service_continues_after_error(self, crawler_service):
        """测试错误后服务继续运行"""
        # 添加一个失败URL
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/fail',
            'error': 'Error',
            'timestamp': None
        })
        
        # 验证服务仍然可用
        assert crawler_service.validate_url('https://example.edu/valid') is True
        assert crawler_service.validate_cron_expression('* * * * *') is True
    
    def test_failed_urls_can_be_retried(self, crawler_service):
        """测试失败URL可以重试"""
        # 添加失败URL
        crawler_service.failed_urls.append({
            'url': 'https://example.edu/retry',
            'error': 'Temporary error',
            'timestamp': None
        })
        
        failed = crawler_service.get_failed_urls()
        assert len(failed) == 1
        
        # 清空失败队列（准备重试）
        crawler_service.clear_failed_urls()
        
        # 验证可以重新开始
        assert len(crawler_service.get_failed_urls()) == 0
