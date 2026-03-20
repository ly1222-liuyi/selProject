"""
监控和日志服务
实现日志记录、性能监控和告警功能
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
from dataclasses import dataclass, asdict
from pathlib import Path

from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings


# 配置日志
def setup_logging():
    """配置应用日志"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 创建logger
    logger = logging.getLogger("campus_knowledge")
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # 文件处理器
    file_handler = logging.FileHandler(settings.log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # 格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # 添加处理器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


# 全局logger实例
logger = setup_logging()


class LogLevel(str, Enum):
    """日志级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AlertSeverity(str, Enum):
    """告警严重程度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class CrawlActivity:
    """爬虫活动日志"""
    task_id: str
    url_count: int
    success_rate: float
    duration: float
    timestamp: datetime
    errors: Optional[List[str]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class QueryActivity:
    """查询活动日志"""
    user_id: str
    query: str
    retrieval_method: str
    response_time: float
    success: bool
    timestamp: datetime
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class SystemError:
    """系统错误日志"""
    error_type: str
    message: str
    stack_trace: str
    context: Dict[str, Any]
    timestamp: datetime
    severity: str = "ERROR"
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class PerformanceMetric:
    """性能指标"""
    name: str
    value: float
    unit: str
    timestamp: datetime
    tags: Dict[str, str]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        return data


@dataclass
class Alert:
    """告警"""
    alert_id: str
    title: str
    message: str
    severity: AlertSeverity
    metric_name: str
    threshold: float
    current_value: float
    timestamp: datetime
    resolved: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['severity'] = self.severity.value
        return data


class PrometheusMetrics:
    """Prometheus指标收集器"""
    
    def __init__(self):
        """初始化Prometheus指标"""
        self.registry = CollectorRegistry()
        
        # 计数器
        self.query_total = Counter(
            'query_total',
            'Total number of queries',
            ['retrieval_method', 'status'],
            registry=self.registry
        )
        
        self.crawl_total = Counter(
            'crawl_total',
            'Total number of crawl tasks',
            ['status'],
            registry=self.registry
        )
        
        self.error_total = Counter(
            'error_total',
            'Total number of errors',
            ['error_type'],
            registry=self.registry
        )
        
        # 直方图（响应时间）
        self.query_duration = Histogram(
            'query_duration_seconds',
            'Query response time in seconds',
            ['retrieval_method'],
            registry=self.registry
        )
        
        self.crawl_duration = Histogram(
            'crawl_duration_seconds',
            'Crawl task duration in seconds',
            registry=self.registry
        )
        
        # 仪表盘（当前值）
        self.active_queries = Gauge(
            'active_queries',
            'Number of active queries',
            registry=self.registry
        )
        
        self.active_crawls = Gauge(
            'active_crawls',
            'Number of active crawl tasks',
            registry=self.registry
        )
    
    def get_metrics(self) -> bytes:
        """获取Prometheus格式的指标"""
        return generate_latest(self.registry)


# 全局Prometheus指标实例
prometheus_metrics = PrometheusMetrics()


class MonitoringService:
    """监控服务"""
    
    def __init__(self):
        """初始化监控服务"""
        self.logger = logger
        self.metrics = prometheus_metrics
        self.alerts: List[Alert] = []
        
        # 告警阈值配置
        self.alert_thresholds = {
            'query_response_time': 5.0,  # 5秒
            'crawl_error_rate': 0.3,     # 30%
            'error_rate': 0.1,           # 10%
        }
    
    def log_crawl_activity(self, activity: CrawlActivity) -> None:
        """记录爬虫活动
        
        验证需求: 7.1
        属性: 19 (操作日志记录完整性)
        """
        # 记录到日志文件
        self.logger.info(
            f"Crawl activity - Task: {activity.task_id}, "
            f"URLs: {activity.url_count}, "
            f"Success rate: {activity.success_rate:.2%}, "
            f"Duration: {activity.duration:.2f}s"
        )
        
        # 记录到Prometheus
        status = 'success' if activity.success_rate > 0.5 else 'failed'
        self.metrics.crawl_total.labels(status=status).inc()
        self.metrics.crawl_duration.observe(activity.duration)
        
        # 检查是否需要告警
        if activity.success_rate < (1 - self.alert_thresholds['crawl_error_rate']):
            self._create_alert(
                title="爬虫任务失败率过高",
                message=f"任务 {activity.task_id} 失败率: {1-activity.success_rate:.2%}",
                severity=AlertSeverity.HIGH,
                metric_name='crawl_error_rate',
                threshold=self.alert_thresholds['crawl_error_rate'],
                current_value=1 - activity.success_rate
            )
    
    def log_query_activity(self, activity: QueryActivity) -> None:
        """记录查询活动
        
        验证需求: 7.2
        属性: 19 (操作日志记录完整性)
        """
        # 记录到日志文件
        log_msg = (
            f"Query activity - User: {activity.user_id}, "
            f"Query: {activity.query[:50]}..., "
            f"Method: {activity.retrieval_method}, "
            f"Response time: {activity.response_time:.2f}s, "
            f"Success: {activity.success}"
        )
        
        if activity.success:
            self.logger.info(log_msg)
        else:
            self.logger.warning(f"{log_msg}, Error: {activity.error_message}")
        
        # 记录到Prometheus
        status = 'success' if activity.success else 'failed'
        self.metrics.query_total.labels(
            retrieval_method=activity.retrieval_method,
            status=status
        ).inc()
        self.metrics.query_duration.labels(
            retrieval_method=activity.retrieval_method
        ).observe(activity.response_time)
        
        # 检查是否需要告警
        if activity.response_time > self.alert_thresholds['query_response_time']:
            self._create_alert(
                title="查询响应时间过长",
                message=f"查询响应时间: {activity.response_time:.2f}s",
                severity=AlertSeverity.MEDIUM,
                metric_name='query_response_time',
                threshold=self.alert_thresholds['query_response_time'],
                current_value=activity.response_time
            )
    
    def log_error(self, error: SystemError) -> None:
        """记录系统错误
        
        验证需求: 7.3
        属性: 19 (操作日志记录完整性)
        """
        # 记录到日志文件
        log_level = getattr(logging, error.severity.upper(), logging.ERROR)
        self.logger.log(
            log_level,
            f"System error - Type: {error.error_type}, "
            f"Message: {error.message}, "
            f"Context: {json.dumps(error.context, ensure_ascii=False)}"
        )
        
        # 记录堆栈跟踪
        if error.stack_trace:
            self.logger.debug(f"Stack trace:\n{error.stack_trace}")
        
        # 记录到Prometheus
        self.metrics.error_total.labels(error_type=error.error_type).inc()
        
        # 创建告警（严重错误）
        if error.severity in ['ERROR', 'CRITICAL']:
            severity = AlertSeverity.HIGH if error.severity == 'ERROR' else AlertSeverity.CRITICAL
            self._create_alert(
                title=f"系统错误: {error.error_type}",
                message=error.message,
                severity=severity,
                metric_name='error_count',
                threshold=0,
                current_value=1
            )
    
    def record_metric(self, metric: PerformanceMetric) -> None:
        """记录性能指标
        
        验证需求: 7.5
        """
        self.logger.debug(
            f"Performance metric - {metric.name}: {metric.value} {metric.unit}, "
            f"Tags: {metric.tags}"
        )
    
    def query_logs(
        self,
        log_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        level: Optional[LogLevel] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """查询日志
        
        验证需求: 7.4
        
        Args:
            log_type: 日志类型 (crawl, query, error)
            start_time: 开始时间
            end_time: 结束时间
            level: 日志级别
            limit: 返回数量限制
        
        Returns:
            日志列表
        """
        logs = []
        
        try:
            with open(settings.log_file, 'r', encoding='utf-8') as f:
                for line in f:
                    # 简单的日志解析（实际应该使用更复杂的解析逻辑）
                    if level and level.value not in line:
                        continue
                    
                    if log_type:
                        if log_type == 'crawl' and 'Crawl activity' not in line:
                            continue
                        if log_type == 'query' and 'Query activity' not in line:
                            continue
                        if log_type == 'error' and 'System error' not in line:
                            continue
                    
                    logs.append({'raw': line.strip()})
                    
                    if len(logs) >= limit:
                        break
        except FileNotFoundError:
            self.logger.warning(f"Log file not found: {settings.log_file}")
        
        return logs
    
    def check_alerts(self) -> List[Alert]:
        """检查未解决的告警
        
        验证需求: 7.5
        属性: 20 (性能告警触发)
        
        Returns:
            未解决的告警列表
        """
        return [alert for alert in self.alerts if not alert.resolved]
    
    def send_alert(self, alert: Alert) -> None:
        """发送告警
        
        验证需求: 7.5
        属性: 20 (性能告警触发)
        
        Args:
            alert: 告警对象
        """
        # 记录告警到日志
        self.logger.warning(
            f"ALERT [{alert.severity.value.upper()}] - {alert.title}: {alert.message}"
        )
        
        # 实际实现中应该发送邮件或webhook通知
        # 这里只是记录到日志
        self.logger.info(f"Alert sent: {alert.alert_id}")
    
    def _create_alert(
        self,
        title: str,
        message: str,
        severity: AlertSeverity,
        metric_name: str,
        threshold: float,
        current_value: float
    ) -> Alert:
        """创建告警
        
        验证需求: 7.5
        属性: 20 (性能告警触发)
        """
        alert = Alert(
            alert_id=f"alert_{datetime.now().timestamp()}",
            title=title,
            message=message,
            severity=severity,
            metric_name=metric_name,
            threshold=threshold,
            current_value=current_value,
            timestamp=datetime.now()
        )
        
        self.alerts.append(alert)
        self.send_alert(alert)
        
        return alert
    
    def resolve_alert(self, alert_id: str) -> bool:
        """解决告警
        
        Args:
            alert_id: 告警ID
        
        Returns:
            是否成功解决
        """
        for alert in self.alerts:
            if alert.alert_id == alert_id:
                alert.resolved = True
                self.logger.info(f"Alert resolved: {alert_id}")
                return True
        
        return False
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """获取指标摘要
        
        Returns:
            指标摘要字典
        """
        return {
            'prometheus_metrics': self.metrics.get_metrics().decode('utf-8'),
            'active_alerts': len(self.check_alerts()),
            'total_alerts': len(self.alerts)
        }


# 全局监控服务实例
monitoring_service = MonitoringService()
