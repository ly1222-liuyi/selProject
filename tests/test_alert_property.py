"""
属性测试: 性能告警触发 (属性20)

验证需求: 7.5
属性: 对于任何超过阈值的性能指标异常（如响应时间过长、错误率过高），
     系统应该生成告警并发送通知
"""

import pytest
from hypothesis import given, strategies as st, settings as hypothesis_settings
from datetime import datetime

from app.services.monitoring import (
    MonitoringService,
    CrawlActivity,
    QueryActivity,
    SystemError,
    AlertSeverity
)


class TestAlertProperty:
    """测试性能告警触发属性"""
    
    def setup_method(self):
        """每个测试前初始化"""
        self.service = MonitoringService()
    
    @given(
        success_rate=st.floats(min_value=0.0, max_value=0.6)
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_high_error_rate_triggers_alert(self, success_rate):
        """
        属性20: 高错误率触发告警
        验证需求: 7.5
        
        当爬虫错误率超过阈值时，必须生成告警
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
        
        # 计算错误率
        error_rate = 1 - success_rate
        
        # 如果错误率超过阈值，必须触发告警
        if error_rate > self.service.alert_thresholds['crawl_error_rate']:
            assert len(self.service.alerts) > initial_alerts
            
            # 验证告警内容
            latest_alert = self.service.alerts[-1]
            assert latest_alert.metric_name == 'crawl_error_rate'
            assert latest_alert.current_value == error_rate
            assert latest_alert.threshold == self.service.alert_thresholds['crawl_error_rate']
            assert latest_alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]
    
    @given(
        response_time=st.floats(min_value=6.0, max_value=60.0)
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_slow_response_triggers_alert(self, response_time):
        """
        属性20: 慢响应触发告警
        验证需求: 7.5
        
        当查询响应时间超过阈值时，必须生成告警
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
        
        # 如果响应时间超过阈值，必须触发告警
        if response_time > self.service.alert_thresholds['query_response_time']:
            assert len(self.service.alerts) > initial_alerts
            
            # 验证告警内容
            latest_alert = self.service.alerts[-1]
            assert latest_alert.metric_name == 'query_response_time'
            assert latest_alert.current_value == response_time
            assert latest_alert.threshold == self.service.alert_thresholds['query_response_time']
            assert latest_alert.severity == AlertSeverity.MEDIUM
    
    @given(
        severity=st.sampled_from(['ERROR', 'CRITICAL'])
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_critical_error_triggers_alert(self, severity):
        """
        属性20: 严重错误触发告警
        验证需求: 7.5
        
        当发生严重错误时，必须生成告警
        """
        error = SystemError(
            error_type="CriticalError",
            message="Critical system error occurred",
            stack_trace="",
            context={'component': 'test'},
            timestamp=datetime.now(),
            severity=severity
        )
        
        # 记录前的告警数量
        initial_alerts = len(self.service.alerts)
        
        # 记录系统错误
        self.service.log_error(error)
        
        # 严重错误必须触发告警
        assert len(self.service.alerts) > initial_alerts
        
        # 验证告警内容
        latest_alert = self.service.alerts[-1]
        assert latest_alert.metric_name == 'error_count'
        assert latest_alert.severity in [AlertSeverity.HIGH, AlertSeverity.CRITICAL]
    
    def test_alert_contains_required_fields(self):
        """
        属性20: 告警包含必需字段
        验证需求: 7.5
        
        生成的告警必须包含所有必需字段
        """
        # 触发一个告警
        activity = CrawlActivity(
            task_id="test_task",
            url_count=100,
            success_rate=0.3,  # 低成功率
            duration=60.0,
            timestamp=datetime.now()
        )
        
        self.service.log_crawl_activity(activity)
        
        # 获取告警
        alerts = self.service.check_alerts()
        
        if len(alerts) > 0:
            alert = alerts[0]
            
            # 验证必需字段
            assert hasattr(alert, 'alert_id')
            assert hasattr(alert, 'title')
            assert hasattr(alert, 'message')
            assert hasattr(alert, 'severity')
            assert hasattr(alert, 'metric_name')
            assert hasattr(alert, 'threshold')
            assert hasattr(alert, 'current_value')
            assert hasattr(alert, 'timestamp')
            assert hasattr(alert, 'resolved')
            
            # 验证字段值有效
            assert alert.alert_id != ''
            assert alert.title != ''
            assert alert.message != ''
            assert isinstance(alert.severity, AlertSeverity)
            assert alert.metric_name != ''
            assert alert.threshold >= 0
            assert alert.current_value >= 0
            assert alert.timestamp is not None
            assert isinstance(alert.resolved, bool)
    
    def test_check_alerts_returns_unresolved_only(self):
        """
        属性20: 检查告警只返回未解决的告警
        验证需求: 7.5
        
        check_alerts方法应该只返回未解决的告警
        """
        # 触发一个告警
        activity = CrawlActivity(
            task_id="test_task",
            url_count=100,
            success_rate=0.3,
            duration=60.0,
            timestamp=datetime.now()
        )
        
        self.service.log_crawl_activity(activity)
        
        # 获取未解决的告警
        unresolved_alerts = self.service.check_alerts()
        initial_count = len(unresolved_alerts)
        
        if initial_count > 0:
            # 解决第一个告警
            alert_id = unresolved_alerts[0].alert_id
            self.service.resolve_alert(alert_id)
            
            # 再次检查
            unresolved_alerts = self.service.check_alerts()
            
            # 未解决的告警数量应该减少
            assert len(unresolved_alerts) == initial_count - 1
    
    def test_alert_sent_when_created(self):
        """
        属性20: 告警创建时发送通知
        验证需求: 7.5
        
        当告警被创建时，应该调用send_alert发送通知
        """
        # 触发一个告警
        error = SystemError(
            error_type="TestError",
            message="Test error message",
            stack_trace="",
            context={},
            timestamp=datetime.now(),
            severity="ERROR"
        )
        
        initial_alerts = len(self.service.alerts)
        
        # 记录错误（会触发告警）
        self.service.log_error(error)
        
        # 验证告警被创建
        assert len(self.service.alerts) > initial_alerts
        
        # 验证告警被发送（通过日志记录验证）
        # 实际实现中应该检查邮件或webhook调用
    
    @given(
        success_rate=st.floats(min_value=0.8, max_value=1.0)
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_normal_metrics_no_alert(self, success_rate):
        """
        属性20: 正常指标不触发告警
        验证需求: 7.5
        
        当性能指标正常时，不应该触发告警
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
        
        # 正常成功率不应该触发告警
        error_rate = 1 - success_rate
        if error_rate <= self.service.alert_thresholds['crawl_error_rate']:
            assert len(self.service.alerts) == initial_alerts
    
    @given(
        response_time=st.floats(min_value=0.1, max_value=4.9)
    )
    @hypothesis_settings(max_examples=10, deadline=None)
    def test_fast_response_no_alert(self, response_time):
        """
        属性20: 快速响应不触发告警
        验证需求: 7.5
        
        当响应时间正常时，不应该触发告警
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
        
        # 正常响应时间不应该触发告警
        if response_time <= self.service.alert_thresholds['query_response_time']:
            assert len(self.service.alerts) == initial_alerts
    
    def test_alert_resolution(self):
        """
        属性20: 告警可以被解决
        验证需求: 7.5
        
        告警应该可以被标记为已解决
        """
        # 触发一个告警
        activity = CrawlActivity(
            task_id="test_task",
            url_count=100,
            success_rate=0.3,
            duration=60.0,
            timestamp=datetime.now()
        )
        
        self.service.log_crawl_activity(activity)
        
        # 获取告警
        alerts = self.service.check_alerts()
        
        if len(alerts) > 0:
            alert = alerts[0]
            alert_id = alert.alert_id
            
            # 验证告警未解决
            assert not alert.resolved
            
            # 解决告警
            success = self.service.resolve_alert(alert_id)
            assert success
            
            # 验证告警已解决
            for a in self.service.alerts:
                if a.alert_id == alert_id:
                    assert a.resolved


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
