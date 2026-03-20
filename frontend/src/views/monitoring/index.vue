<template>
  <div class="monitoring-page">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <el-statistic title="活跃告警" :value="stats.activeAlerts">
            <template #prefix>
              <el-icon color="#f5222d"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <el-statistic title="总告警数" :value="stats.totalAlerts">
            <template #prefix>
              <el-icon color="#faad14"><Bell /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card>
          <el-statistic title="系统状态" value="正常">
            <template #prefix>
              <el-icon color="#52c41a"><CircleCheck /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="header-actions">
          <span>告警列表</span>
          <div>
            <el-radio-group v-model="alertFilter" @change="loadAlerts">
              <el-radio-button :label="undefined">全部</el-radio-button>
              <el-radio-button :label="false">未解决</el-radio-button>
              <el-radio-button :label="true">已解决</el-radio-button>
            </el-radio-group>
            <el-button @click="loadAlerts" style="margin-left: 12px">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </div>
      </template>

      <el-table :data="alerts" v-loading="loading" style="width: 100%">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="severity" label="严重程度" width="120">
          <template #default="{ row }">
            <el-tag :type="getSeverityTagType(row.severity)">
              {{ getSeverityLabel(row.severity) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="metric_name" label="指标" width="150" />
        <el-table-column label="阈值/当前值" width="150">
          <template #default="{ row }">
            {{ row.threshold }} / {{ row.current_value.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="timestamp" label="时间" width="180" />
        <el-table-column prop="resolved" label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.resolved" type="success">已解决</el-tag>
            <el-tag v-else type="danger">未解决</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              v-if="!row.resolved"
              size="small"
              type="primary"
              @click="handleResolve(row)"
            >
              解决
            </el-button>
            <el-button
              size="small"
              @click="handleViewDetail(row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>Prometheus 指标</span>
      </template>
      <el-input
        v-model="prometheusMetrics"
        type="textarea"
        :rows="10"
        readonly
        placeholder="加载中..."
      />
    </el-card>

    <!-- 告警详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="告警详情" width="600px">
      <el-descriptions :column="1" border v-if="currentAlert">
        <el-descriptions-item label="告警ID">
          {{ currentAlert.alert_id }}
        </el-descriptions-item>
        <el-descriptions-item label="标题">
          {{ currentAlert.title }}
        </el-descriptions-item>
        <el-descriptions-item label="消息">
          {{ currentAlert.message }}
        </el-descriptions-item>
        <el-descriptions-item label="严重程度">
          <el-tag :type="getSeverityTagType(currentAlert.severity)">
            {{ getSeverityLabel(currentAlert.severity) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="指标名称">
          {{ currentAlert.metric_name }}
        </el-descriptions-item>
        <el-descriptions-item label="阈值">
          {{ currentAlert.threshold }}
        </el-descriptions-item>
        <el-descriptions-item label="当前值">
          {{ currentAlert.current_value.toFixed(2) }}
        </el-descriptions-item>
        <el-descriptions-item label="时间">
          {{ currentAlert.timestamp }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag v-if="currentAlert.resolved" type="success">已解决</el-tag>
          <el-tag v-else type="danger">未解决</el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getAlerts,
  resolveAlert,
  getMetrics,
  Alert
} from '@/api/monitoring'

const loading = ref(false)
const alerts = ref<Alert[]>([])
const alertFilter = ref<boolean | undefined>(undefined)
const prometheusMetrics = ref('')

const stats = ref({
  activeAlerts: 0,
  totalAlerts: 0
})

const detailDialogVisible = ref(false)
const currentAlert = ref<Alert | null>(null)

const getSeverityLabel = (severity: string) => {
  const labels: Record<string, string> = {
    critical: '严重',
    warning: '警告',
    info: '信息'
  }
  return labels[severity] || severity
}

const getSeverityTagType = (severity: string) => {
  const types: Record<string, any> = {
    critical: 'danger',
    warning: 'warning',
    info: 'info'
  }
  return types[severity] || ''
}

const loadAlerts = async () => {
  loading.value = true
  try {
    alerts.value = await getAlerts(alertFilter.value)
  } catch (error) {
    console.error('加载告警列表失败:', error)
  } finally {
    loading.value = false
  }
}

const loadMetrics = async () => {
  try {
    const res = await getMetrics()
    stats.value.activeAlerts = res.active_alerts
    stats.value.totalAlerts = res.total_alerts
    prometheusMetrics.value = res.prometheus_metrics
  } catch (error) {
    console.error('加载指标失败:', error)
  }
}

const handleResolve = async (alert: Alert) => {
  try {
    await ElMessageBox.confirm('确定要解决此告警吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await resolveAlert(alert.alert_id)
    ElMessage.success('告警已解决')
    await loadAlerts()
    await loadMetrics()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('解决告警失败:', error)
    }
  }
}

const handleViewDetail = (alert: Alert) => {
  currentAlert.value = alert
  detailDialogVisible.value = true
}

onMounted(() => {
  loadAlerts()
  loadMetrics()
  // 每30秒刷新一次
  setInterval(() => {
    loadAlerts()
    loadMetrics()
  }, 30000)
})
</script>

<style scoped lang="scss">
.monitoring-page {
  .header-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}
</style>
