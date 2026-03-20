import request from './request'

export interface LogEntry {
  timestamp: string
  level: string
  log_type: string
  message: string
  metadata?: any
}

export interface Alert {
  alert_id: string
  title: string
  message: string
  severity: string
  metric_name: string
  threshold: number
  current_value: number
  timestamp: string
  resolved: boolean
}

export interface MetricsSummary {
  prometheus_metrics: string
  active_alerts: number
  total_alerts: number
}

// 查询日志
export const queryLogs = (params: {
  log_type?: string
  level?: string
  limit?: number
}) => {
  return request.get<any, { logs: LogEntry[]; total: number }>(
    '/monitoring/logs',
    { params }
  )
}

// 获取告警列表
export const getAlerts = (resolved?: boolean) => {
  return request.get<any, Alert[]>('/monitoring/alerts', {
    params: { resolved }
  })
}

// 解决告警
export const resolveAlert = (alertId: string) => {
  return request.post(`/monitoring/alerts/${alertId}/resolve`)
}

// 获取指标摘要
export const getMetrics = () => {
  return request.get<any, MetricsSummary>('/monitoring/metrics')
}

// 获取Prometheus指标
export const getPrometheusMetrics = () => {
  return request.get<any, string>('/monitoring/metrics/prometheus')
}

// 健康检查
export const healthCheck = () => {
  return request.get('/monitoring/health')
}
