<template>
  <div class="security-dashboard-container">
    <!-- 扫描进展看板 -->
    <div class="scan-dashboard" :class="{ 'is-completed': !scanning && result }">
      <!-- 顶部：当前活动 -->
      <div class="dashboard-header">
        <div class="scan-status-indicator" v-if="scanning">
          <el-icon class="rotating"><Loading /></el-icon>
          <span>正在深度扫描中...</span>
        </div>
        <div class="scan-status-indicator success" v-else-if="result">
          <el-icon><CircleCheckFilled /></el-icon>
          <span>扫描已完成</span>
        </div>
        <div class="scan-status-indicator failed" v-else-if="status?.status === 'failed'">
          <el-icon><CircleCloseFilled /></el-icon>
          <span>扫描失败</span>
        </div>
        <div class="current-url-display" v-if="scanning && currentUrl">
          <span class="label">正在检测:</span>
          <span class="url" :title="currentUrl">{{ currentUrl }}</span>
        </div>
      </div>
      
      <!-- 中部：统计卡片 -->
      <div class="stats-grid">
        <div 
          class="stat-card blue clickable" 
          :class="{ active: activeTab === 'pages' }"
          @click="activeTab = 'pages'"
        >
          <div class="icon-wrapper"><el-icon><Document /></el-icon></div>
          <div class="stat-info">
            <div class="stat-value">{{ pagesCount }}</div>
            <div class="stat-label">已扫描页面</div>
          </div>
        </div>
        <div 
          class="stat-card red clickable"
          :class="{ active: activeTab === 'issues' }"
          @click="activeTab = 'issues'"
        >
          <div class="icon-wrapper"><el-icon><Warning /></el-icon></div>
          <div class="stat-info">
            <div class="stat-value">{{ issuesCount }}</div>
            <div class="stat-label">发现问题</div>
          </div>
        </div>
        <div 
          class="stat-card orange clickable"
          :class="{ active: activeTab === 'links' }"
          @click="activeTab = 'links'"
        >
          <div class="icon-wrapper"><el-icon><Link /></el-icon></div>
          <div class="stat-info">
            <div class="stat-value">{{ externalLinksCount }}</div>
            <div class="stat-label">外部链接</div>
          </div>
        </div>
      </div>
      
      <!-- 底部：进度条 (仅扫描时显示) -->
      <div class="scan-progress-bar" v-if="scanning">
        <div class="progress-info">
          <span>扫描进度</span>
          <span>已扫描 {{ pagesCount }} 页 (无上限)</span>
        </div>
        <el-progress 
          :percentage="100" 
          :stroke-width="10" 
          :show-text="false" 
          striped 
          striped-flow 
          :duration="10"
          :indeterminate="true"
        />
      </div>

      <!-- 底部详情列表 (Tab切换) -->
      <div class="scan-details-tabs">
        <!-- 页面列表 -->
        <div v-show="activeTab === 'pages'" class="detail-tab-pane">
          <div class="col-header"><el-icon><Document /></el-icon> 已扫描页面 ({{ pagesList.length }})</div>
          <div class="finding-list full-width">
            <div class="finding-item page" v-for="(url, i) in pagesList" :key="i">
              <span class="index">{{ pagesList.length - i }}</span>
              <a :href="url" target="_blank" class="text link-text" :title="url">{{ url }}</a>
            </div>
            <div v-if="!pagesList.length" class="empty-text">
                {{ scanning ? '等待扫描...' : '未扫描到页面' }}
            </div>
          </div>
        </div>

        <!-- 问题列表 -->
        <div v-show="activeTab === 'issues'" class="detail-tab-pane">
          <div class="col-header">
            <div class="header-left">
              <el-icon><Warning /></el-icon> 发现的问题 ({{ issuesList.length }})
            </div>
            <!-- 严重程度分布条 -->
            <div class="severity-bar" v-if="issuesList.length > 0">
              <el-tooltip content="严重" v-if="issuesSummary.critical > 0">
                <span class="bar-segment critical" :style="{ width: (issuesSummary.critical / issuesList.length * 100) + '%' }"></span>
              </el-tooltip>
              <el-tooltip content="高危" v-if="issuesSummary.high > 0">
                <span class="bar-segment high" :style="{ width: (issuesSummary.high / issuesList.length * 100) + '%' }"></span>
              </el-tooltip>
              <el-tooltip content="中危" v-if="issuesSummary.medium > 0">
                <span class="bar-segment medium" :style="{ width: (issuesSummary.medium / issuesList.length * 100) + '%' }"></span>
              </el-tooltip>
              <el-tooltip content="低危" v-if="issuesSummary.low > 0">
                <span class="bar-segment low" :style="{ width: (issuesSummary.low / issuesList.length * 100) + '%' }"></span>
              </el-tooltip>
            </div>
          </div>
          
          <div class="finding-list full-width">
            <div class="finding-item issue" v-for="(issue, i) in issuesList" :key="i" @click="toggleIssueExpand(i)" :class="{ expanded: expandedIssueIndices.includes(i) }">
              <div class="issue-summary-row">
                <el-tag size="small" :type="getSeverityTagType(issue.severity)" class="severity-tag">{{ getSeverityLabel(issue.severity) }}</el-tag>
                <span class="text" :title="issue.title">{{ issue.title }}</span>
                <span class="type-tag">{{ issue.issue_type }}</span>
                <el-icon class="expand-icon" :class="{ rotated: expandedIssueIndices.includes(i) }"><ArrowRight /></el-icon>
              </div>
              <!-- 详情部分：点击展开 -->
              <div class="issue-detail-row" v-show="expandedIssueIndices.includes(i)" @click.stop>
                <div class="detail-item">
                  <span class="label">涉及页面:</span>
                  <a :href="issue.url" target="_blank" class="value link">{{ issue.url }}</a>
                </div>
                <div class="detail-item" v-if="issue.description">
                  <span class="label">问题描述:</span>
                  <span class="value">{{ issue.description }}</span>
                </div>
                <div class="detail-item" v-if="issue.evidence">
                  <span class="label">证据:</span>
                  <span class="value code">{{ issue.evidence }}</span>
                </div>
                <div class="detail-item" v-if="issue.recommendation">
                  <span class="label">修复建议:</span>
                  <span class="value">{{ issue.recommendation }}</span>
                </div>
              </div>
            </div>
            <div v-if="!issuesList.length" class="empty-text">
                {{ scanning ? '暂无新问题' : '未发现安全问题' }}
            </div>
          </div>
        </div>

        <!-- 外链列表 -->
        <div v-show="activeTab === 'links'" class="detail-tab-pane">
          <div class="col-header"><el-icon><Link /></el-icon> 发现的外链 ({{ externalLinksList.length }})</div>
          <div class="finding-list full-width">
            <div class="finding-item link" v-for="(link, i) in externalLinksList" :key="i">
              <span class="index">{{ externalLinksList.length - i }}</span>
              <a :href="link.url" target="_blank" class="text link-text" :title="link.url">{{ link.url }}</a>
              <el-tag v-if="link.suspicious" type="danger" size="small" effect="plain">可疑</el-tag>
              <div class="link-source" v-if="link.found_on" style="font-size: 11px; color: #999; margin-left: 10px;">
                (来源: <a :href="link.found_on" target="_blank" style="color: #999; text-decoration: none; border-bottom: 1px dashed #ccc;">{{ truncateUrl(link.found_on) }}</a>)
              </div>
            </div>
            <div v-if="!externalLinksList.length" class="empty-text">
                {{ scanning ? '暂无新外链' : '未发现外部链接' }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { 
  Loading, 
  CircleCheckFilled, 
  CircleCloseFilled, 
  Document, 
  Warning, 
  Link,
  ArrowRight
} from '@element-plus/icons-vue'
import { SecurityScanResultData, SecurityScanStatusResponse, SecurityIssueItem, ExternalLinkItem } from '@/api/query'

const props = defineProps<{
  result: SecurityScanResultData | null
  scanning: boolean
  status: SecurityScanStatusResponse | null
  accumulatedPages: string[]
  accumulatedIssues: SecurityIssueItem[]
  accumulatedExternalLinks: ExternalLinkItem[]
}>()

const activeTab = ref<string>('links')
const expandedIssueIndices = ref<number[]>([])

const toggleIssueExpand = (index: number) => {
  const i = expandedIssueIndices.value.indexOf(index)
  if (i > -1) {
    expandedIssueIndices.value.splice(i, 1)
  } else {
    expandedIssueIndices.value.push(index)
  }
}

// 计算属性：优先使用result中的数据，否则使用status或accumulated的数据
const currentUrl = computed(() => {
  return props.status?.current_url || props.status?.target_domain
})

const pagesCount = computed(() => {
  if (props.result) return props.result.pages_scanned
  return props.accumulatedPages.length || props.status?.pages_scanned || 0
})

const issuesCount = computed(() => {
  if (props.result) return props.result.issues.length
  return props.accumulatedIssues.length || props.status?.issues_count || 0
})

const externalLinksCount = computed(() => {
  if (props.result) return props.result.external_links?.length || 0
  return props.accumulatedExternalLinks.length || props.status?.external_links_count || 0
})

const pagesList = computed(() => {
  // 如果有完整结果，虽然result中没有pages列表(search_results是Any[])，但我们可以尝试使用accumulatedPages作为后备
  // 注意：SecurityReport模型有scanned_pages字段，对应result.search_results
  if (props.result && props.result.search_results && props.result.search_results.length > 0) {
      // 假设search_results是字符串列表或对象列表，这里简单处理为只要URL
      return props.result.search_results.map((p: any) => typeof p === 'string' ? p : p.url)
  }
  return props.accumulatedPages
})

const issuesList = computed(() => {
  if (props.result) return props.result.issues
  return props.accumulatedIssues
})

const externalLinksList = computed(() => {
  if (props.result) return props.result.external_links || []
  return props.accumulatedExternalLinks
})

const issuesSummary = computed(() => {
  if (props.result) return props.result.issues_summary
  
  // 实时计算summary
  const summary = {
    critical: 0,
    high: 0,
    medium: 0,
    low: 0,
    info: 0
  }
  
  props.accumulatedIssues.forEach(issue => {
    if (issue.severity in summary) {
      summary[issue.severity as keyof typeof summary]++
    }
  })
  
  return summary
})

// 辅助函数
const truncateUrl = (url: string) => {
  if (!url) return ''
  return url.length > 40 ? url.substring(0, 37) + '...' : url
}

const getSeverityLabel = (severity: string) => {
  const labels: Record<string, string> = {
    critical: '严重',
    high: '高危',
    medium: '中危',
    low: '低危',
    info: '信息'
  }
  return labels[severity] || severity
}

const getSeverityTagType = (severity: string) => {
  const types: Record<string, any> = {
    critical: 'danger',
    high: 'danger',
    medium: 'warning',
    low: 'info',
    info: ''
  }
  return types[severity] || 'info'
}
</script>

<style scoped>
/* 仪表盘样式 */
.scan-dashboard {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid var(--el-border-color-lighter);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.scan-dashboard.is-completed {
  border-color: var(--el-color-success-light-5);
  box-shadow: 0 4px 20px rgba(103, 194, 58, 0.1);
}

.dashboard-header {
  padding: 16px 20px;
  background: #f8fafc;
  border-bottom: 1px solid var(--el-border-color-lighter);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.scan-status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--el-color-primary);
  font-weight: 600;
}

.scan-status-indicator.success {
  color: var(--el-color-success);
}

.scan-status-indicator.failed {
  color: var(--el-color-danger);
}

.current-url-display {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  max-width: 60%;
}

.current-url-display .label {
  color: var(--el-text-color-secondary);
  white-space: nowrap;
}

.current-url-display .url {
  color: var(--el-text-color-primary);
  font-family: monospace;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 20px;
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 8px;
  background: #f8f9fa;
  border: 1px solid transparent;
  transition: all 0.2s;
  cursor: pointer;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.stat-card.active {
  background: white;
  border-color: currentColor;
}

.stat-card.blue { color: #409eff; }
.stat-card.blue.active { background-color: #ecf5ff; }
.stat-card.blue .icon-wrapper { background: rgba(64, 158, 255, 0.1); }

.stat-card.red { color: #f56c6c; }
.stat-card.red.active { background-color: #fef0f0; }
.stat-card.red .icon-wrapper { background: rgba(245, 108, 108, 0.1); }

.stat-card.orange { color: #e6a23c; }
.stat-card.orange.active { background-color: #fdf6ec; }
.stat-card.orange .icon-wrapper { background: rgba(230, 162, 60, 0.1); }

.icon-wrapper {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.scan-progress-bar {
  padding: 0 20px 20px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-bottom: 6px;
}

.scan-details-tabs {
  border-top: 1px solid var(--el-border-color-lighter);
}

.detail-tab-pane {
  padding: 0;
  max-height: 400px;
  overflow-y: auto;
}

.col-header {
  padding: 12px 20px;
  background: #fcfcfc;
  border-bottom: 1px solid var(--el-border-color-lighter);
  font-weight: 600;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  position: sticky;
  top: 0;
  z-index: 10;
  color: var(--el-text-color-regular);
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.severity-bar {
  flex: 1;
  max-width: 200px;
  height: 6px;
  background: #e4e7ed;
  border-radius: 3px;
  overflow: hidden;
  display: flex;
  margin-left: 12px;
}

.bar-segment {
  height: 100%;
}

.bar-segment.critical { background: #8b0000; }
.bar-segment.high { background: #f56c6c; }
.bar-segment.medium { background: #e6a23c; }
.bar-segment.low { background: #909399; }

.finding-list {
  display: flex;
  flex-direction: column;
}

.finding-item {
  padding: 10px 20px;
  border-bottom: 1px solid var(--el-border-color-lighter);
  font-size: 13px;
  display: flex;
  align-items: center;
  transition: background-color 0.2s;
}

.finding-item:last-child {
  border-bottom: none;
}

.finding-item:hover {
  background-color: #f5f7fa;
}

.finding-item .index {
  color: #c0c4cc;
  margin-right: 12px;
  width: 24px;
  font-family: monospace;
}

.finding-item .link-text {
  color: var(--el-color-primary);
  text-decoration: none;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.finding-item.issue {
  flex-direction: column;
  align-items: stretch;
  cursor: pointer;
  padding: 0;
}

.finding-item.issue:hover {
  background-color: transparent;
}

.issue-summary-row {
  display: flex;
  align-items: center;
  padding: 10px 20px;
  transition: background-color 0.2s;
}

.issue-summary-row:hover {
  background-color: #f5f7fa;
}

.issue-detail-row {
  padding: 12px 20px;
  background-color: #fdfdfd;
  border-top: 1px solid var(--el-border-color-lighter);
  font-size: 13px;
  color: var(--el-text-color-regular);
}

.severity-tag {
  margin-right: 12px;
  width: 50px;
  text-align: center;
}

.type-tag {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  background-color: var(--el-fill-color);
  padding: 2px 6px;
  border-radius: 4px;
  margin-left: 10px;
}

.finding-item.issue .text {
  flex: 1;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.expand-icon {
  margin-left: 10px;
  color: var(--el-text-color-secondary);
  transition: transform 0.3s;
}

.expand-icon.rotated {
  transform: rotate(90deg);
}

.detail-item {
  margin-bottom: 8px;
  display: flex;
  align-items: flex-start;
}

.detail-item:last-child {
  margin-bottom: 0;
}

.detail-item .label {
  width: 70px;
  color: var(--el-text-color-secondary);
  flex-shrink: 0;
}

.detail-item .value {
  flex: 1;
  word-break: break-all;
}

.detail-item .value.code {
  font-family: monospace;
  background-color: var(--el-fill-color);
  padding: 2px 4px;
  border-radius: 4px;
  color: #f56c6c;
}

.detail-item .value.link {
  color: var(--el-color-primary);
  text-decoration: underline;
}

.empty-text {
  padding: 30px;
  text-align: center;
  color: var(--el-text-color-secondary);
  font-size: 13px;
}

.rotating {
  animation: rotate 2s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
