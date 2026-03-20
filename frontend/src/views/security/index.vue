<template>
  <div class="security-page">
    <!-- 列表视图 -->
    <div v-if="!selectedReport" class="security-list-view">
      <div class="page-header">
        <div class="header-left">
          <h1 class="page-title">安全管理</h1>
          <span class="page-subtitle">查看和管理历史安全扫描报告</span>
        </div>
        <div class="header-right">
             <!-- 未来可以添加手动新建扫描按钮 -->
        </div>
      </div>

      <div class="security-cards-grid">
        <div 
          v-for="report in reports" 
          :key="report.id" 
          class="security-card"
          @click="selectReport(report)"
        >
          <div class="card-icon" style="background-color: #f56c6c;">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="card-title">{{ report.domain }}</div>
          <div class="card-stats">
            <span class="stat-item">{{ report.issues_count }} 个问题</span>
            <span class="stat-divider">·</span>
            <span class="stat-item">{{ report.external_links_count }} 个外链</span>
          </div>
          <div class="card-desc">
            扫描时间: {{ formatDateTime(report.created_at) }}
            <br>
            任务ID: {{ report.task_id }}
          </div>
          
          <div class="card-footer">
            <span class="status-tag" :class="report.status">
                {{ formatStatus(report.status) }}
            </span>
             <!-- 删除按钮 -->
             <el-button 
                text 
                class="delete-btn" 
                size="small" 
                @click.stop="handleDeleteReport(report)"
             >
                <el-icon><Delete /></el-icon>
             </el-button>
          </div>
        </div>
        
        <!-- 空状态 -->
        <div v-if="reports.length === 0 && !loading" class="empty-state">
            <el-empty description="暂无安全扫描报告" />
        </div>
      </div>
      
       <!-- 分页 -->
       <div class="pagination-wrapper" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[12, 24, 36, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="loadReports"
          @size-change="loadReports"
        />
      </div>
    </div>

    <!-- 详情视图 -->
    <div v-else class="security-detail-view">
        <el-card class="header-card">
            <div class="header-actions">
              <div class="title-section">
                <el-button text @click="backToList" class="back-btn">
                  <el-icon><ArrowLeft /></el-icon>
                  返回
                </el-button>
                <el-divider direction="vertical" />
                <div class="kb-icon" style="background-color: #f56c6c;">
                  <el-icon><Warning /></el-icon>
                </div>
                <span class="page-title">{{ selectedReport.domain }}</span>
                <el-tag :type="getStatusType(selectedReport.status)">{{ formatStatus(selectedReport.status) }}</el-tag>
              </div>
            </div>
        </el-card>

        <el-card class="content-card">
            <el-tabs v-model="activeTab">
                <el-tab-pane label="发现的问题" name="issues">
                    <el-table :data="reportDetail?.issues || []" style="width: 100%">
                        <el-table-column prop="severity" label="严重程度" width="100">
                            <template #default="scope">
                                <el-tag :type="getSeverityTagType(scope.row.severity)">{{ getSeverityLabel(scope.row.severity) }}</el-tag>
                            </template>
                        </el-table-column>
                        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
                        <el-table-column prop="url" label="URL" min-width="300" show-overflow-tooltip>
                             <template #default="scope">
                                <a :href="scope.row.url" target="_blank" class="link">{{ scope.row.url }}</a>
                             </template>
                        </el-table-column>
                        <el-table-column label="操作" width="100">
                            <template #default="scope">
                                <el-popover placement="left" title="详情" :width="400" trigger="click">
                                    <template #reference>
                                        <el-button size="small">详情</el-button>
                                    </template>
                                    <div class="issue-detail-popover">
                                        <p><strong>描述:</strong> {{ scope.row.description }}</p>
                                        <p v-if="scope.row.recommendation"><strong>建议:</strong> {{ scope.row.recommendation }}</p>
                                        <p v-if="scope.row.evidence"><strong>证据:</strong> <code>{{ scope.row.evidence }}</code></p>
                                    </div>
                                </el-popover>
                            </template>
                        </el-table-column>
                    </el-table>
                </el-tab-pane>
                <el-tab-pane label="外部链接" name="external_links">
                    <el-table :data="reportDetail?.external_links || []" style="width: 100%">
                        <el-table-column prop="url" label="外链 URL" min-width="300" show-overflow-tooltip>
                            <template #default="scope">
                                <a :href="scope.row.url" target="_blank" class="link">{{ scope.row.url }}</a>
                            </template>
                        </el-table-column>
                        <el-table-column prop="found_on" label="来源页面" min-width="300" show-overflow-tooltip>
                            <template #default="scope">
                                <a :href="scope.row.found_on" target="_blank" class="link-secondary">{{ scope.row.found_on }}</a>
                            </template>
                        </el-table-column>
                        <el-table-column prop="suspicious" label="状态" width="100">
                             <template #default="scope">
                                <el-tag v-if="scope.row.suspicious" type="danger">可疑</el-tag>
                                <el-tag v-else type="success">正常</el-tag>
                             </template>
                        </el-table-column>
                    </el-table>
                </el-tab-pane>
                <el-tab-pane label="已扫描链接" name="scanned_pages">
                    <el-table :data="reportDetail?.scanned_pages || []" style="width: 100%">
                         <el-table-column prop="title" label="页面标题" min-width="200" show-overflow-tooltip />
                         <el-table-column prop="url" label="页面 URL" min-width="400" show-overflow-tooltip>
                            <template #default="scope">
                                <a :href="scope.row.url" target="_blank" class="link">{{ scope.row.url }}</a>
                            </template>
                        </el-table-column>
                    </el-table>
                </el-tab-pane>
                 <el-tab-pane label="原始数据" name="raw">
                    <pre>{{ JSON.stringify(reportDetail, null, 2) }}</pre>
                </el-tab-pane>
            </el-tabs>
        </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Warning, Delete, ArrowLeft, Folder } from '@element-plus/icons-vue'
import axios from 'axios'
import dayjs from 'dayjs'

interface Issue {
    severity: string
    title: string
    url: string
    description: string
    recommendation?: string
    evidence?: string
}

interface ExternalLink {
    url: string
    found_on: string
    suspicious: boolean
}

interface SecurityReportItem {
  id: string
  domain: string
  task_id: string
  status: string
  start_time: string
  end_time: string
  pages_scanned: number
  issues_count: number
  external_links_count: number
  created_at: string
  issues?: Issue[]
  external_links?: ExternalLink[]
  scanned_pages?: Array<{title: string, url: string}>
  issues_summary?: Record<string, number>
}

const loading = ref(false)
const reports = ref<SecurityReportItem[]>([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(12)

const selectedReport = ref<SecurityReportItem | null>(null)
const reportDetail = ref<SecurityReportItem | null>(null)
const activeTab = ref('issues')

const loadReports = async () => {
  loading.value = true
  try {
    const res = await axios.get('/api/security/reports', {
        params: { page: currentPage.value, page_size: pageSize.value }
    })
    reports.value = res.data.items
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('加载报告失败')
  } finally {
    loading.value = false
  }
}

const selectReport = async (report: SecurityReportItem) => {
    selectedReport.value = report
    // Load Detail
    try {
        const res = await axios.get(`/api/security/reports/${report.id}`)
        reportDetail.value = res.data
    } catch (error) {
        ElMessage.error('加载详情失败')
    }
}

const backToList = () => {
    selectedReport.value = null
    reportDetail.value = null
}

    const handleDeleteReport = async (report: SecurityReportItem) => {
    try {
        await ElMessageBox.confirm('确定要删除该报告吗?', '提示', {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning',
            confirmButtonClass: 'custom-confirm-btn' // Custom class for styling
        })
        await axios.delete(`/api/security/reports/${report.id}`)
        ElMessage.success('删除成功')
        loadReports()
    } catch (e) {
        // Cancelled or Error
    }
}

const formatDateTime = (dateStr: string) => {
    if (!dateStr) return '-'
    return dayjs(dateStr).format('YYYY-MM-DD HH:mm:ss')
}

const formatStatus = (status: string) => {
    const map: Record<string, string> = {
        'completed': '完成',
        'failed': '失败',
        'stopped': '停止',
        'pending': '等待中',
        'running': '进行中'
    }
    return map[status] || status
}

const getStatusType = (status: string) => {
    const map: Record<string, string> = {
        'completed': 'success',
        'failed': 'danger',
        'stopped': 'info',
        'running': '',
        'pending': 'info'
    }
    return map[status] || ''
}

const getSeverityTagType = (severity: string) => {
    const map: Record<string, string> = {
        'critical': 'danger',
        'high': 'danger',
        'medium': 'warning',
        'low': 'info',
        'info': 'info'
    }
    return map[severity] || 'info'
}

const getSeverityLabel = (severity: string) => {
    const map: Record<string, string> = {
        'critical': '严重',
        'high': '高危',
        'medium': '中危',
        'low': '低危',
        'info': '信息'
    }
    return map[severity] || severity
}

onMounted(() => {
    loadReports()
})
</script>

<style scoped>
.security-page {
  height: 100%;
  padding: 24px;
  background-color: #f5f7fa;
  overflow-y: auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: #1f2329;
  margin: 0 0 8px 0;
}

.page-subtitle {
  font-size: 14px;
  color: #8f959e;
}

.security-cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.security-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #dee0e3;
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
}

.security-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #4285f4;
}

.card-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  color: #fff;
  font-size: 24px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f2329;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-stats {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  font-size: 13px;
  color: #646a73;
}

.stat-divider {
  margin: 0 8px;
  color: #dee0e3;
}

.card-desc {
  font-size: 12px;
  color: #8f959e;
  margin-bottom: 16px;
  line-height: 1.5;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid #f2f3f5;
  padding-top: 12px;
}

.status-tag {
    font-size: 12px;
    padding: 2px 6px;
    border-radius: 4px;
    background: #f0f9eb;
    color: #67c23a;
}
.status-tag.failed {
    background: #fef0f0;
    color: #f56c6c;
}

.delete-btn {
    color: #f56c6c;
}
.delete-btn:hover {
    background-color: #fef0f0;
}

/* Detail View */
.security-detail-view {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.header-card {
    border-radius: 8px;
}

.header-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.title-section {
    display: flex;
    align-items: center;
    gap: 12px;
}

.kb-icon {
    width: 32px;
    height: 32px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
}

.content-card {
    min-height: 500px;
}

.link {
    color: #409eff;
    text-decoration: none;
}
.link:hover {
    text-decoration: underline;
}
.link-secondary {
    color: #909399;
    text-decoration: none;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>

<!-- Global styles for ElMessageBox customized buttons -->
<style>
.custom-confirm-btn.el-button {
    --el-button-bg-color: #ffffff !important;
    --el-button-text-color: #409eff !important;
    --el-button-border-color: #dcdfe6 !important;
    --el-button-hover-bg-color: #ecf5ff !important;
    --el-button-hover-text-color: #409eff !important;
    --el-button-hover-border-color: #c6e2ff !important;
    
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #dcdfe6 !important;
    color: #409eff !important;
}
.custom-confirm-btn.el-button:hover,
.custom-confirm-btn.el-button:focus {
    background: #ecf5ff !important;
    background-color: #ecf5ff !important;
    color: #409eff !important;
    border-color: #c6e2ff !important;
}
</style>
