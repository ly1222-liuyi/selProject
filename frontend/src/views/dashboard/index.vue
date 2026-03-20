<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#1890ff"><ChatDotRound /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalQueries }}</div>
              <div class="stat-label">总查询数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#52c41a"><Reading /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.totalDocuments }}</div>
              <div class="stat-label">知识库文档</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#faad14"><Connection /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.activeTasks }}</div>
              <div class="stat-label">活跃爬虫</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <el-icon class="stat-icon" color="#f5222d"><Warning /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.activeAlerts }}</div>
              <div class="stat-label">活跃告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>查询趋势</span>
          </template>
          <div ref="queryChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>检索方式分布</span>
          </template>
          <div ref="methodChartRef" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>最近查询</span>
          </template>
          <el-table :data="recentQueries" style="width: 100%">
            <el-table-column prop="query" label="查询内容" />
            <el-table-column prop="retrieval_method" label="检索方式" width="120">
              <template #default="{ row }">
                <el-tag :type="getMethodTagType(row.retrieval_method)">
                  {{ getMethodLabel(row.retrieval_method) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="confidence" label="置信度" width="100">
              <template #default="{ row }">
                {{ (row.confidence * 100).toFixed(0) }}%
              </template>
            </el-table-column>
            <el-table-column prop="timestamp" label="时间" width="180" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getCrawlerTasks } from '@/api/crawler'
import { getAlerts } from '@/api/monitoring'

const stats = ref({
  totalQueries: 1234,
  totalDocuments: 567,
  activeTasks: 0,
  activeAlerts: 0
})

const recentQueries = ref([
  {
    query: '如何申请奖学金',
    retrieval_method: 'knowledge_base',
    confidence: 0.92,
    timestamp: '2024-01-15 10:30:00'
  },
  {
    query: '选课系统使用方法',
    retrieval_method: 'knowledge_base',
    confidence: 0.88,
    timestamp: '2024-01-15 10:25:00'
  },
  {
    query: '最新疫情政策',
    retrieval_method: 'web_search',
    confidence: 0.75,
    timestamp: '2024-01-15 10:20:00'
  }
])

const queryChartRef = ref<HTMLElement>()
const methodChartRef = ref<HTMLElement>()

const getMethodLabel = (method: string) => {
  const labels: Record<string, string> = {
    knowledge_base: '知识库',
    web_search: '网络搜索',
    playwright: '实时操作',
    none: '无结果'
  }
  return labels[method] || method
}

const getMethodTagType = (method: string) => {
  const types: Record<string, any> = {
    knowledge_base: 'success',
    web_search: 'warning',
    playwright: 'info',
    none: 'danger'
  }
  return types[method] || ''
}

const initQueryChart = () => {
  if (!queryChartRef.value) return
  
  const chart = echarts.init(queryChartRef.value)
  chart.setOption({
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8ecf8',
      borderWidth: 1,
      textStyle: {
        color: '#333'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
      axisLine: {
        lineStyle: {
          color: '#e8ecf8'
        }
      },
      axisLabel: {
        color: '#666'
      }
    },
    yAxis: {
      type: 'value',
      axisLine: {
        lineStyle: {
          color: '#e8ecf8'
        }
      },
      axisLabel: {
        color: '#666'
      },
      splitLine: {
        lineStyle: {
          color: '#f0f0f0'
        }
      }
    },
    series: [
      {
        name: '查询数',
        type: 'line',
        smooth: true,
        data: [120, 132, 101, 134, 90, 230, 210],
        lineStyle: {
          width: 3,
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ])
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(102, 126, 234, 0.3)' },
            { offset: 1, color: 'rgba(118, 75, 162, 0.05)' }
          ])
        },
        itemStyle: {
          color: '#667eea',
          borderWidth: 2,
          borderColor: '#fff'
        }
      }
    ]
  })
}

const initMethodChart = () => {
  if (!methodChartRef.value) return
  
  const chart = echarts.init(methodChartRef.value)
  chart.setOption({
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8ecf8',
      borderWidth: 1,
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      bottom: '5%',
      left: 'center',
      textStyle: {
        color: '#666'
      }
    },
    color: ['#667eea', '#764ba2', '#f093fb', '#4facfe'],
    series: [
      {
        name: '检索方式',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(102, 126, 234, 0.5)'
          }
        },
        labelLine: {
          show: false
        },
        data: [
          { value: 735, name: '知识库检索' },
          { value: 310, name: '网络搜索' },
          { value: 234, name: '实时操作' }
        ]
      }
    ]
  })
}

const loadStats = async () => {
  try {
    const [tasks, alerts] = await Promise.all([
      getCrawlerTasks('active'),
      getAlerts(false)
    ])
    stats.value.activeTasks = tasks.length
    stats.value.activeAlerts = alerts.length
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

onMounted(async () => {
  await loadStats()
  await nextTick()
  initQueryChart()
  initMethodChart()
})
</script>

<style scoped lang="scss">
.dashboard {
  .stat-card {
    border-radius: 12px;
    background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
    border: 1px solid #e8ecf8;
    transition: all 0.3s ease;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 24px rgba(102, 126, 234, 0.2);
    }

    .stat-content {
      display: flex;
      align-items: center;
      gap: 16px;

      .stat-icon {
        font-size: 48px;
        padding: 12px;
        border-radius: 12px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
      }

      .stat-info {
        .stat-value {
          font-size: 32px;
          font-weight: 700;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }

        .stat-label {
          font-size: 14px;
          color: #999;
          margin-top: 4px;
        }
      }
    }
  }
}
</style>
