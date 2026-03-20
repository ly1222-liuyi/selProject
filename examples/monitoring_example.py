"""
监控和日志系统使用示例
演示如何使用监控服务记录日志、查询日志和管理告警
"""

import asyncio
from datetime import datetime
import traceback

from app.services.monitoring import (
    monitoring_service,
    CrawlActivity,
    QueryActivity,
    SystemError,
    PerformanceMetric,
    LogLevel
)


async def example_crawl_logging():
    """示例：记录爬虫活动"""
    print("\n=== 示例1: 记录爬虫活动 ===")
    
    # 创建爬虫活动记录
    activity = CrawlActivity(
        task_id="task_001",
        url_count=100,
        success_rate=0.95,
        duration=120.5,
        timestamp=datetime.now(),
        errors=["Failed to fetch: http://example.com/page1"]
    )
    
    # 记录爬虫活动
    monitoring_service.log_crawl_activity(activity)
    print(f"✅ 已记录爬虫活动: {activity.task_id}")
    print(f"   URL数量: {activity.url_count}")
    print(f"   成功率: {activity.success_rate:.2%}")
    print(f"   持续时间: {activity.duration:.2f}秒")


async def example_query_logging():
    """示例：记录查询活动"""
    print("\n=== 示例2: 记录查询活动 ===")
    
    # 创建查询活动记录
    activity = QueryActivity(
        user_id="user_123",
        query="如何申请奖学金",
        retrieval_method="knowledge_base",
        response_time=0.85,
        success=True,
        timestamp=datetime.now()
    )
    
    # 记录查询活动
    monitoring_service.log_query_activity(activity)
    print(f"✅ 已记录查询活动")
    print(f"   用户: {activity.user_id}")
    print(f"   查询: {activity.query}")
    print(f"   检索方法: {activity.retrieval_method}")
    print(f"   响应时间: {activity.response_time:.2f}秒")


async def example_error_logging():
    """示例：记录系统错误"""
    print("\n=== 示例3: 记录系统错误 ===")
    
    try:
        # 模拟一个错误
        raise ValueError("数据库连接失败")
    except Exception as e:
        # 创建错误记录
        error = SystemError(
            error_type=type(e).__name__,
            message=str(e),
            stack_trace=traceback.format_exc(),
            context={
                'component': 'database',
                'operation': 'connect',
                'host': 'localhost'
            },
            timestamp=datetime.now(),
            severity="ERROR"
        )
        
        # 记录错误
        monitoring_service.log_error(error)
        print(f"✅ 已记录系统错误")
        print(f"   错误类型: {error.error_type}")
        print(f"   错误消息: {error.message}")
        print(f"   严重程度: {error.severity}")


async def example_performance_metric():
    """示例：记录性能指标"""
    print("\n=== 示例4: 记录性能指标 ===")
    
    # 创建性能指标
    metric = PerformanceMetric(
        name="query_latency",
        value=0.125,
        unit="seconds",
        timestamp=datetime.now(),
        tags={
            'method': 'knowledge_base',
            'status': 'success'
        }
    )
    
    # 记录性能指标
    monitoring_service.record_metric(metric)
    print(f"✅ 已记录性能指标")
    print(f"   指标名称: {metric.name}")
    print(f"   指标值: {metric.value} {metric.unit}")
    print(f"   标签: {metric.tags}")


async def example_query_logs():
    """示例：查询日志"""
    print("\n=== 示例5: 查询日志 ===")
    
    # 查询最近的查询日志
    logs = monitoring_service.query_logs(
        log_type='query',
        level=LogLevel.INFO,
        limit=10
    )
    
    print(f"✅ 查询到 {len(logs)} 条日志")
    for i, log in enumerate(logs[:3], 1):
        print(f"   {i}. {log.get('raw', '')[:100]}...")


async def example_check_alerts():
    """示例：检查告警"""
    print("\n=== 示例6: 检查告警 ===")
    
    # 触发一个告警（低成功率）
    activity = CrawlActivity(
        task_id="task_002",
        url_count=100,
        success_rate=0.5,  # 低成功率
        duration=60.0,
        timestamp=datetime.now()
    )
    monitoring_service.log_crawl_activity(activity)
    
    # 检查未解决的告警
    alerts = monitoring_service.check_alerts()
    
    print(f"✅ 当前有 {len(alerts)} 个未解决的告警")
    for i, alert in enumerate(alerts, 1):
        print(f"\n   告警 {i}:")
        print(f"   - ID: {alert.alert_id}")
        print(f"   - 标题: {alert.title}")
        print(f"   - 消息: {alert.message}")
        print(f"   - 严重程度: {alert.severity.value}")
        print(f"   - 指标: {alert.metric_name}")
        print(f"   - 阈值: {alert.threshold}")
        print(f"   - 当前值: {alert.current_value}")


async def example_resolve_alert():
    """示例：解决告警"""
    print("\n=== 示例7: 解决告警 ===")
    
    # 获取未解决的告警
    alerts = monitoring_service.check_alerts()
    
    if alerts:
        alert = alerts[0]
        alert_id = alert.alert_id
        
        print(f"正在解决告警: {alert_id}")
        
        # 解决告警
        success = monitoring_service.resolve_alert(alert_id)
        
        if success:
            print(f"✅ 告警已解决: {alert_id}")
        else:
            print(f"❌ 告警解决失败: {alert_id}")
        
        # 再次检查
        remaining_alerts = monitoring_service.check_alerts()
        print(f"剩余未解决告警: {len(remaining_alerts)} 个")
    else:
        print("当前没有未解决的告警")


async def example_get_metrics_summary():
    """示例：获取指标摘要"""
    print("\n=== 示例8: 获取指标摘要 ===")
    
    # 获取指标摘要
    summary = monitoring_service.get_metrics_summary()
    
    print(f"✅ 指标摘要:")
    print(f"   活跃告警数: {summary['active_alerts']}")
    print(f"   总告警数: {summary['total_alerts']}")
    print(f"\n   Prometheus指标 (前200字符):")
    print(f"   {summary['prometheus_metrics'][:200]}...")


async def main():
    """主函数"""
    print("=" * 60)
    print("监控和日志系统使用示例")
    print("=" * 60)
    
    # 运行所有示例
    await example_crawl_logging()
    await example_query_logging()
    await example_error_logging()
    await example_performance_metric()
    await example_query_logs()
    await example_check_alerts()
    await example_resolve_alert()
    await example_get_metrics_summary()
    
    print("\n" + "=" * 60)
    print("所有示例执行完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
