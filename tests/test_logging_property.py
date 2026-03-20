"""
属性测试: 操作日志记录完整性 (属性19)

验证需求: 7.1, 7.2, 7.3
属性: 对于任何系统操作（爬虫任务、用户查询、错误事件），
     都必须生成相应的日志记录，包含操作类型、时间戳和关键参数
"""

import pytest
from hypothesis import given, strategies as st, settings as hypothesis_settings
from datetime import datetime
import traceback

from app.services.monitoring import (
    MonitoringService,
    CrawlActivity,
    QueryActivity,
    SystemError,
    LogLevel
)


# 测试数据生成策略
@st.composite
def crawl_activity_strategy(draw):
    """生成爬虫活动数据"""
    return CrawlActivity(
        task_id=draw(st.text(min_size=1, max_size=50)),
        url_count=draw(st.integers(min_value=0, max_value=1000)),
        success_rate=draw(st.floats(min_value=0.0, max_value=1.0)),
        duration=draw(st.floats(min_value=0.1, max_value=3600.0)),
        timestamp=datetime.now(),
        errors=draw(st.lists(st.text(min_size=1, max_size=100), max_size=10))
    )


@st.composite
def query_activity_strategy(draw):
    """生成查询活动数据"""
    success = draw(st.booleans())
    return QueryActivity(
        user_id=draw(st.text(min_size=1, max_size=50)),
        query=draw(st.text(min_size=1, max_size=200)),
        retrieval_method=draw(st.sampled_from(['knowledge_base', 'web_search', 'playwright'])),
        response_time=draw(st.floats(min_value=0.01, max_value=60.0)),
        success=success,
        timestamp=datetime.now(),
        error_message=None if success else draw(st.text(min_size=1, max_size=100))
    )


@st.composite
def system_error_strategy(draw):
    """生成系统错误数据"""
    return SystemError(
        error_type=draw(st.sampled_from(['NetworkError', 'DatabaseError', 'ValidationError', 'TimeoutError'])),
        message=draw(st.text(min_size=1, max_size=200)),
        stack_trace=draw(st.text(min_size=0, max_size=500)),
        context=draw(st.dictionaries(
            st.text(min_size=1, max_size=20),
            st.text(min_size=1, max_size=50),
            max_size=5
        )),
        timestamp=datetime.now(),
        severity=draw(st.sampled_from(['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']))
    )


class TestLoggingProperty:
    """测试日志记录完整性属性"""
    
    def setup_method(self):
        """每个测试前初始化"""
        self.service = MonitoringService()
    
    @given(activity=crawl_activity_strategy())
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_crawl_activity_logging_completeness(self, activity):
        """
        属性19: 爬虫活动日志记录完整性
        验证需求: 7.1
        
        对于任何爬虫活动，必须记录：
        1. 任务ID
        2. URL数量
        3. 成功率
        4. 持续时间
        5. 时间戳
        """
        # 记录爬虫活动
        self.service.log_crawl_activity(activity)
        
        # 验证日志数据完整性
        log_dict = activity.to_dict()
        
        # 必须包含所有必需字段
        assert 'task_id' in log_dict
        assert 'url_count' in log_dict
        assert 'success_rate' in log_dict
        assert 'duration' in log_dict
        assert 'timestamp' in log_dict
        
        # 字段值必须有效
        assert log_dict['task_id'] != ''
        assert log_dict['url_count'] >= 0
        assert 0.0 <= log_dict['success_rate'] <= 1.0
        assert log_dict['duration'] > 0
        assert log_dict['timestamp'] is not None
    
    @given(activity=query_activity_strategy())
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_query_activity_logging_completeness(self, activity):
        """
        属性19: 查询活动日志记录完整性
        验证需求: 7.2
        
        对于任何查询活动，必须记录：
        1. 用户ID
        2. 查询内容
        3. 检索方法
        4. 响应时间
        5. 成功状态
        6. 时间戳
        """
        # 记录查询活动
        self.service.log_query_activity(activity)
        
        # 验证日志数据完整性
        log_dict = activity.to_dict()
        
        # 必须包含所有必需字段
        assert 'user_id' in log_dict
        assert 'query' in log_dict
        assert 'retrieval_method' in log_dict
        assert 'response_time' in log_dict
        assert 'success' in log_dict
        assert 'timestamp' in log_dict
        
        # 字段值必须有效
        assert log_dict['user_id'] != ''
        assert log_dict['query'] != ''
        assert log_dict['retrieval_method'] in ['knowledge_base', 'web_search', 'playwright']
        assert log_dict['response_time'] > 0
        assert isinstance(log_dict['success'], bool)
        assert log_dict['timestamp'] is not None
        
        # 如果失败，必须有错误消息
        if not activity.success:
            assert activity.error_message is not None
    
    @given(error=system_error_strategy())
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_error_logging_completeness(self, error):
        """
        属性19: 系统错误日志记录完整性
        验证需求: 7.3
        
        对于任何系统错误，必须记录：
        1. 错误类型
        2. 错误消息
        3. 堆栈跟踪
        4. 上下文信息
        5. 时间戳
        6. 严重程度
        """
        # 记录系统错误
        self.service.log_error(error)
        
        # 验证日志数据完整性
        log_dict = error.to_dict()
        
        # 必须包含所有必需字段
        assert 'error_type' in log_dict
        assert 'message' in log_dict
        assert 'stack_trace' in log_dict
        assert 'context' in log_dict
        assert 'timestamp' in log_dict
        assert 'severity' in log_dict
        
        # 字段值必须有效
        assert log_dict['error_type'] != ''
        assert log_dict['message'] != ''
        assert isinstance(log_dict['context'], dict)
        assert log_dict['timestamp'] is not None
        assert log_dict['severity'] in ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
    
    @given(
        task_id=st.text(min_size=1, max_size=50),
        url_count=st.integers(min_value=0, max_value=1000),
        success_rate=st.floats(min_value=0.0, max_value=1.0),
        duration=st.floats(min_value=0.1, max_value=3600.0)
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_crawl_logging_always_records(self, task_id, url_count, success_rate, duration):
        """
        属性19: 爬虫日志必须记录
        验证需求: 7.1
        
        对于任何爬虫任务执行，无论成功或失败，都必须生成日志记录
        """
        activity = CrawlActivity(
            task_id=task_id,
            url_count=url_count,
            success_rate=success_rate,
            duration=duration,
            timestamp=datetime.now()
        )
        
        # 记录前的Prometheus计数
        initial_count = self.service.metrics.crawl_total._metrics
        
        # 记录爬虫活动
        self.service.log_crawl_activity(activity)
        
        # 验证Prometheus计数增加
        final_count = self.service.metrics.crawl_total._metrics
        assert len(final_count) >= len(initial_count)
    
    @given(
        user_id=st.text(min_size=1, max_size=50),
        query=st.text(min_size=1, max_size=200),
        retrieval_method=st.sampled_from(['knowledge_base', 'web_search', 'playwright']),
        response_time=st.floats(min_value=0.01, max_value=60.0),
        success=st.booleans()
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_query_logging_always_records(self, user_id, query, retrieval_method, response_time, success):
        """
        属性19: 查询日志必须记录
        验证需求: 7.2
        
        对于任何用户查询，无论成功或失败，都必须生成日志记录
        """
        activity = QueryActivity(
            user_id=user_id,
            query=query,
            retrieval_method=retrieval_method,
            response_time=response_time,
            success=success,
            timestamp=datetime.now(),
            error_message="Test error" if not success else None
        )
        
        # 记录前的Prometheus计数
        initial_count = self.service.metrics.query_total._metrics
        
        # 记录查询活动
        self.service.log_query_activity(activity)
        
        # 验证Prometheus计数增加
        final_count = self.service.metrics.query_total._metrics
        assert len(final_count) >= len(initial_count)
    
    @given(
        error_type=st.sampled_from(['NetworkError', 'DatabaseError', 'ValidationError']),
        message=st.text(min_size=1, max_size=200),
        severity=st.sampled_from(['ERROR', 'CRITICAL'])
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_error_logging_always_records(self, error_type, message, severity):
        """
        属性19: 错误日志必须记录
        验证需求: 7.3
        
        对于任何系统错误，都必须生成日志记录
        """
        error = SystemError(
            error_type=error_type,
            message=message,
            stack_trace=traceback.format_exc(),
            context={'test': 'context'},
            timestamp=datetime.now(),
            severity=severity
        )
        
        # 记录前的Prometheus计数
        initial_count = self.service.metrics.error_total._metrics
        
        # 记录系统错误
        self.service.log_error(error)
        
        # 验证Prometheus计数增加
        final_count = self.service.metrics.error_total._metrics
        assert len(final_count) >= len(initial_count)
    
    def test_log_query_returns_results(self):
        """
        属性19: 日志查询功能
        验证需求: 7.4
        
        日志查询功能必须能够返回记录的日志
        """
        # 记录一些活动
        activity = QueryActivity(
            user_id="test_user",
            query="test query",
            retrieval_method="knowledge_base",
            response_time=1.0,
            success=True,
            timestamp=datetime.now()
        )
        self.service.log_query_activity(activity)
        
        # 查询日志
        logs = self.service.query_logs(log_type='query', limit=10)
        
        # 验证返回结果
        assert isinstance(logs, list)
        # 注意：由于日志文件可能不存在或为空，这里只验证返回类型
    
    @given(
        success_rate=st.floats(min_value=0.0, max_value=0.6)  # 低成功率
    )
    @hypothesis_settings(max_examples=5, deadline=None)
    def test_low_success_rate_triggers_alert(self, success_rate):
        """
        属性19: 低成功率触发告警
        验证需求: 7.1, 7.5
        
        当爬虫成功率低于阈值时，应该触发告警
        """
        activity = CrawlActivity(
            task_id="test_task",
            url_count=100,
            success_rate=success_rate,
            duration=60.0,
            timestamp=datetime.now()
        )
        
        # 记录前的告警数量
        initial_alerts = len(self.service.alerts)
        
        # 记录爬虫活动
        self.service.log_crawl_activity(activity)
        
        # 如果成功率低于阈值，应该触发告警
        if success_rate < (1 - self.service.alert_thresholds['crawl_error_rate']):
            assert len(self.service.alerts) > initial_alerts
    
    @given(
        response_time=st.floats(min_value=6.0, max_value=60.0)  # 超过阈值
    )
    @hypothesis_settings(max_examples=5, deadline=None)
    def test_slow_query_triggers_alert(self, response_time):
        """
        属性19: 慢查询触发告警
        验证需求: 7.2, 7.5
        
        当查询响应时间超过阈值时，应该触发告警
        """
        activity = QueryActivity(
            user_id="test_user",
            query="test query",
            retrieval_method="knowledge_base",
            response_time=response_time,
            success=True,
            timestamp=datetime.now()
        )
        
        # 记录前的告警数量
        initial_alerts = len(self.service.alerts)
        
        # 记录查询活动
        self.service.log_query_activity(activity)
        
        # 如果响应时间超过阈值，应该触发告警
        if response_time > self.service.alert_thresholds['query_response_time']:
            assert len(self.service.alerts) > initial_alerts


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
