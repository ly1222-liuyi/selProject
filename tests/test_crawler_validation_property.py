"""
爬虫配置验证属性测试
Feature: campus-knowledge-agent, Property 1: 配置验证完整性
验证需求: 1.1

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from typing import List, Dict, Any

from app.services.crawler import CrawlerService
from app.services.knowledge_base import KnowledgeBaseService


# ============================================================================
# 测试fixtures
# ============================================================================

@pytest.fixture
def crawler_service():
    """创建爬虫服务实例（不需要数据库）"""
    # 创建一个mock的知识库服务
    kb_service = None  # 配置验证不需要知识库
    return CrawlerService(kb_service)


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def valid_url_strategy(draw):
    """生成有效的URL"""
    scheme = draw(st.sampled_from(['http', 'https']))
    domain = draw(st.text(
        min_size=3,
        max_size=20,
        alphabet=st.characters(whitelist_categories=('Ll', 'Nd'))
    ))
    tld = draw(st.sampled_from(['com', 'edu', 'org', 'cn']))
    path = draw(st.text(
        min_size=0,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Ll', 'Nd', 'Pd'))
    ))
    
    url = f"{scheme}://{domain}.{tld}"
    if path:
        url += f"/{path}"
    
    return url


@st.composite
def invalid_url_strategy(draw):
    """生成无效的URL"""
    # 各种无效URL格式
    invalid_formats = [
        '',  # 空字符串
        'not-a-url',  # 没有协议
        'ftp://example.com',  # 不支持的协议（如果只支持http/https）
        'http://',  # 没有域名
        '://example.com',  # 没有协议
        'http://  ',  # 只有空格
    ]
    
    return draw(st.sampled_from(invalid_formats))


@st.composite
def valid_cron_strategy(draw):
    """生成有效的cron表达式"""
    # 简单的cron表达式：5个字段
    minute = draw(st.sampled_from(['*', '0', '15', '30', '45', '0-59']))
    hour = draw(st.sampled_from(['*', '0', '12', '18', '0-23']))
    day = draw(st.sampled_from(['*', '1', '15', '1-31']))
    month = draw(st.sampled_from(['*', '1', '6', '12', '1-12']))
    weekday = draw(st.sampled_from(['*', '0', '1', '5', '0-6']))
    
    return f"{minute} {hour} {day} {month} {weekday}"


@st.composite
def invalid_cron_strategy(draw):
    """生成无效的cron表达式"""
    invalid_formats = [
        '',  # 空字符串
        '* * *',  # 字段太少
        '* * * * * * *',  # 字段太多
        'invalid cron',  # 完全无效
        '   ',  # 只有空格
    ]
    
    return draw(st.sampled_from(invalid_formats))


@st.composite
def valid_crawl_rules_strategy(draw):
    """生成有效的爬取规则"""
    num_rules = draw(st.integers(min_value=1, max_value=5))
    rules = []
    
    for _ in range(num_rules):
        # 生成非空白的selector
        selector = draw(st.text(
            min_size=1,
            max_size=50,
            alphabet=st.characters(blacklist_characters=' \t\n\r')
        ))
        # 确保selector不为空且不是纯空格
        assume(selector and selector.strip())
        
        rule = {
            'selector': selector,
            'extract_fields': draw(st.lists(
                st.text(min_size=1, max_size=20),
                min_size=1,
                max_size=5
            )),
            'follow_links': draw(st.booleans()),
            'max_depth': draw(st.integers(min_value=1, max_value=5))
        }
        rules.append(rule)
    
    return rules


@st.composite
def invalid_crawl_rules_strategy(draw):
    """生成无效的爬取规则"""
    invalid_types = [
        [],  # 空列表
        [{}],  # 缺少必需字段
        [{'selector': 'div'}],  # 缺少extract_fields
        [{'extract_fields': ['title']}],  # 缺少selector
        [{'selector': 123, 'extract_fields': ['title']}],  # selector类型错误
        [{'selector': 'div', 'extract_fields': 'title'}],  # extract_fields类型错误
        [{'selector': 'div', 'extract_fields': []}],  # extract_fields为空
    ]
    
    return draw(st.sampled_from(invalid_types))


# ============================================================================
# 属性测试
# ============================================================================

class TestConfigurationValidationProperty:
    """
    测试配置验证完整性
    Feature: campus-knowledge-agent, Property 1: 配置验证完整性
    """
    
    @given(valid_url_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_valid_urls_accepted(self, crawler_service, url):
        """
        属性 1: 配置验证完整性 - URL验证
        对于任何有效的URL，系统应该接受它
        
        验证需求: 1.1
        """
        assert crawler_service.validate_url(url) is True, \
            f"有效的URL应该被接受: {url}"
    
    @given(invalid_url_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_invalid_urls_rejected(self, crawler_service, url):
        """
        测试无效URL被拒绝
        """
        assert crawler_service.validate_url(url) is False, \
            f"无效的URL应该被拒绝: {url}"
    
    @given(valid_cron_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_valid_cron_expressions_accepted(self, crawler_service, cron_expr):
        """
        属性 1: 配置验证完整性 - Cron表达式验证
        对于任何有效的cron表达式，系统应该接受它
        
        验证需求: 1.1
        """
        assert crawler_service.validate_cron_expression(cron_expr) is True, \
            f"有效的cron表达式应该被接受: {cron_expr}"
    
    @given(invalid_cron_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_invalid_cron_expressions_rejected(self, crawler_service, cron_expr):
        """
        测试无效cron表达式被拒绝
        """
        assert crawler_service.validate_cron_expression(cron_expr) is False, \
            f"无效的cron表达式应该被拒绝: {cron_expr}"
    
    @given(valid_crawl_rules_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_valid_crawl_rules_accepted(self, crawler_service, rules):
        """
        属性 1: 配置验证完整性 - 爬取规则验证
        对于任何有效的爬取规则，系统应该接受它
        
        验证需求: 1.1
        """
        assert crawler_service.validate_crawl_rules(rules) is True, \
            f"有效的爬取规则应该被接受"
    
    @given(invalid_crawl_rules_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_invalid_crawl_rules_rejected(self, crawler_service, rules):
        """
        测试无效爬取规则被拒绝
        """
        assert crawler_service.validate_crawl_rules(rules) is False, \
            f"无效的爬取规则应该被拒绝"


class TestURLValidationEdgeCases:
    """测试URL验证的边缘情况"""
    
    def test_url_with_port(self, crawler_service):
        """测试带端口的URL"""
        assert crawler_service.validate_url("http://example.com:8080") is True
    
    def test_url_with_query_params(self, crawler_service):
        """测试带查询参数的URL"""
        assert crawler_service.validate_url("https://example.com/path?key=value") is True
    
    def test_url_with_fragment(self, crawler_service):
        """测试带片段的URL"""
        assert crawler_service.validate_url("https://example.com/path#section") is True
    
    def test_url_with_special_chars(self, crawler_service):
        """测试带特殊字符的URL"""
        assert crawler_service.validate_url("https://example.com/path%20with%20spaces") is True
    
    def test_localhost_url(self, crawler_service):
        """测试localhost URL"""
        assert crawler_service.validate_url("http://localhost:3000") is True
    
    def test_ip_address_url(self, crawler_service):
        """测试IP地址URL"""
        assert crawler_service.validate_url("http://192.168.1.1") is True


class TestCronValidationEdgeCases:
    """测试Cron表达式验证的边缘情况"""
    
    def test_cron_with_ranges(self, crawler_service):
        """测试带范围的cron表达式"""
        assert crawler_service.validate_cron_expression("0-30 * * * *") is True
    
    def test_cron_with_steps(self, crawler_service):
        """测试带步长的cron表达式"""
        assert crawler_service.validate_cron_expression("*/15 * * * *") is True
    
    def test_cron_with_lists(self, crawler_service):
        """测试带列表的cron表达式"""
        assert crawler_service.validate_cron_expression("0,15,30,45 * * * *") is True
    
    def test_cron_six_fields(self, crawler_service):
        """测试6字段cron表达式（包含秒）"""
        assert crawler_service.validate_cron_expression("0 0 * * * *") is True
    
    def test_cron_with_extra_spaces(self, crawler_service):
        """测试带额外空格的cron表达式"""
        # 应该被拒绝或正确处理
        result = crawler_service.validate_cron_expression("*  *  *  *  *")
        # 取决于实现，可能接受也可能拒绝
        assert isinstance(result, bool)


class TestCrawlRulesValidationEdgeCases:
    """测试爬取规则验证的边缘情况"""
    
    def test_single_rule(self, crawler_service):
        """测试单个规则"""
        rules = [{
            'selector': 'div.content',
            'extract_fields': ['title', 'content']
        }]
        assert crawler_service.validate_crawl_rules(rules) is True
    
    def test_rule_with_all_fields(self, crawler_service):
        """测试包含所有字段的规则"""
        rules = [{
            'selector': 'div.content',
            'extract_fields': ['title'],
            'follow_links': True,
            'max_depth': 3
        }]
        assert crawler_service.validate_crawl_rules(rules) is True
    
    def test_rule_with_minimal_fields(self, crawler_service):
        """测试只包含必需字段的规则"""
        rules = [{
            'selector': 'div',
            'extract_fields': ['text']
        }]
        assert crawler_service.validate_crawl_rules(rules) is True
    
    def test_multiple_rules(self, crawler_service):
        """测试多个规则"""
        rules = [
            {'selector': 'h1', 'extract_fields': ['title']},
            {'selector': 'p', 'extract_fields': ['content']},
            {'selector': 'a', 'extract_fields': ['href']}
        ]
        assert crawler_service.validate_crawl_rules(rules) is True
    
    def test_rule_with_empty_selector(self, crawler_service):
        """测试空selector"""
        rules = [{
            'selector': '',
            'extract_fields': ['title']
        }]
        # 空selector应该被拒绝
        assert crawler_service.validate_crawl_rules(rules) is False
    
    def test_rule_with_none_values(self, crawler_service):
        """测试None值"""
        rules = [{
            'selector': None,
            'extract_fields': ['title']
        }]
        assert crawler_service.validate_crawl_rules(rules) is False


class TestValidationConsistency:
    """测试验证的一致性"""
    
    @given(valid_url_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_url_validation_idempotent(self, crawler_service, url):
        """
        测试URL验证的幂等性
        多次验证同一个URL应该得到相同结果
        """
        result1 = crawler_service.validate_url(url)
        result2 = crawler_service.validate_url(url)
        result3 = crawler_service.validate_url(url)
        
        assert result1 == result2 == result3, \
            "URL验证应该是幂等的"
    
    @given(valid_cron_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_cron_validation_idempotent(self, crawler_service, cron_expr):
        """
        测试cron验证的幂等性
        """
        result1 = crawler_service.validate_cron_expression(cron_expr)
        result2 = crawler_service.validate_cron_expression(cron_expr)
        result3 = crawler_service.validate_cron_expression(cron_expr)
        
        assert result1 == result2 == result3, \
            "Cron验证应该是幂等的"
    
    @given(valid_crawl_rules_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_rules_validation_idempotent(self, crawler_service, rules):
        """
        测试规则验证的幂等性
        """
        result1 = crawler_service.validate_crawl_rules(rules)
        result2 = crawler_service.validate_crawl_rules(rules)
        result3 = crawler_service.validate_crawl_rules(rules)
        
        assert result1 == result2 == result3, \
            "规则验证应该是幂等的"
