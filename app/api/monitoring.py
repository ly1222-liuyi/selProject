"""
监控和日志API端点
"""

from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

from app.services.monitoring import (
    monitoring_service,
    LogLevel,
    AlertSeverity,
    Alert
)


router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])


class LogQueryRequest(BaseModel):
    """日志查询请求"""
    log_type: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    level: Optional[LogLevel] = None
    limit: int = 100


class LogQueryResponse(BaseModel):
    """日志查询响应"""
    logs: List[Dict[str, Any]]
    total: int


class AlertResponse(BaseModel):
    """告警响应"""
    alert_id: str
    title: str
    message: str
    severity: str
    metric_name: str
    threshold: float
    current_value: float
    timestamp: datetime
    resolved: bool


class MetricsSummaryResponse(BaseModel):
    """指标摘要响应"""
    prometheus_metrics: str
    active_alerts: int
    total_alerts: int


@router.get("/logs", response_model=LogQueryResponse)
async def query_logs(
    log_type: Optional[str] = Query(None, description="日志类型: crawl, query, error"),
    level: Optional[LogLevel] = Query(None, description="日志级别"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量限制")
):
    """查询日志
    
    验证需求: 7.4
    
    Args:
        log_type: 日志类型
        level: 日志级别
        limit: 返回数量限制
    
    Returns:
        日志列表
    """
    try:
        logs = monitoring_service.query_logs(
            log_type=log_type,
            level=level,
            limit=limit
        )
        
        return LogQueryResponse(
            logs=logs,
            total=len(logs)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询日志失败: {str(e)}")


@router.get("/alerts", response_model=List[AlertResponse])
async def get_alerts(
    resolved: Optional[bool] = Query(None, description="是否已解决")
):
    """获取告警列表
    
    验证需求: 7.5
    
    Args:
        resolved: 是否已解决（None表示全部）
    
    Returns:
        告警列表
    """
    try:
        if resolved is None:
            alerts = monitoring_service.alerts
        else:
            alerts = [a for a in monitoring_service.alerts if a.resolved == resolved]
        
        return [
            AlertResponse(
                alert_id=alert.alert_id,
                title=alert.title,
                message=alert.message,
                severity=alert.severity.value,
                metric_name=alert.metric_name,
                threshold=alert.threshold,
                current_value=alert.current_value,
                timestamp=alert.timestamp,
                resolved=alert.resolved
            )
            for alert in alerts
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取告警失败: {str(e)}")


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """解决告警
    
    Args:
        alert_id: 告警ID
    
    Returns:
        操作结果
    """
    try:
        success = monitoring_service.resolve_alert(alert_id)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"告警不存在: {alert_id}")
        
        return {"message": "告警已解决", "alert_id": alert_id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解决告警失败: {str(e)}")


@router.get("/metrics", response_model=MetricsSummaryResponse)
async def get_metrics():
    """获取性能指标摘要
    
    验证需求: 7.5
    
    Returns:
        指标摘要
    """
    try:
        summary = monitoring_service.get_metrics_summary()
        
        return MetricsSummaryResponse(
            prometheus_metrics=summary['prometheus_metrics'],
            active_alerts=summary['active_alerts'],
            total_alerts=summary['total_alerts']
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取指标失败: {str(e)}")


@router.get("/metrics/prometheus")
async def get_prometheus_metrics():
    """获取Prometheus格式的指标
    
    用于Prometheus抓取
    
    Returns:
        Prometheus格式的指标
    """
    from fastapi.responses import Response
    
    try:
        metrics = monitoring_service.metrics.get_metrics()
        return Response(content=metrics, media_type="text/plain")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取Prometheus指标失败: {str(e)}")


@router.get("/health")
async def health_check():
    """健康检查
    
    Returns:
        健康状态
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_alerts": len(monitoring_service.check_alerts())
    }
