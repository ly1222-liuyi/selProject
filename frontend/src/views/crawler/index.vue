<template>
  <div class="crawler-page">
    <!-- 页面标题和操作 -->
    <el-card class="header-card">
      <div class="page-header">
        <div class="header-left">
          <h2 class="page-title">
            <el-icon><IconSetting /></el-icon>
            爬虫管理
          </h2>
          <p class="page-desc">配置和管理网页爬取任务，支持定时调度和递归爬取</p>
        </div>
        <div class="header-right">
          <el-button class="execute-btn" @click="handleCreate">
            <el-icon><IconPlus /></el-icon>
            新建任务
          </el-button>
          <el-button @click="handleOpenConfig">
            <el-icon><IconSetting /></el-icon>
            全局配置
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 筛选和列表 -->
    <el-card class="list-card">
      <div class="filter-bar">
        <el-select v-model="statusFilter" placeholder="状态筛选" clearable @change="loadTasks" style="width: 150px">
          <el-option v-for="s in TASK_STATUSES" :key="s.value" :label="s.label" :value="s.value" />
        </el-select>
        <el-button @click="loadTasks" :loading="loading">
          <el-icon><IconRefresh /></el-icon>
          刷新
        </el-button>
      </div>

      <el-table :data="tasks" v-loading="loading" style="width: 100%">
        <el-table-column prop="name" label="任务名称" min-width="150">
          <template #default="{ row }">
            <div class="task-name">
              <span>{{ row.name }}</span>
              <el-tag v-if="row.task_type === 'keyword'" size="small" type="warning">全网</el-tag>
              <el-tag v-else-if="row.task_type === 'security'" size="small" type="danger">安全</el-tag>
              <el-tag v-else-if="row.crawl_mode === 'single'" size="small" type="info">单页面</el-tag>
              <el-tag v-else size="small" type="primary">递归</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="target_url" label="目标/关键词" min-width="200">
          <template #default="{ row }">
            <template v-if="row.task_type === 'keyword'">
              <span class="keyword-text">🔍 {{ row.search_keywords }}</span>
            </template>
            <template v-else>
              <el-link :href="row.target_url" target="_blank" type="primary" class="url-link">
                {{ truncateUrl(row.target_url) }}
              </el-link>
            </template>
          </template>
        </el-table-column>
        <el-table-column prop="schedule_preset" label="执行周期" width="100">
          <template #default="{ row }">
            <span>{{ getScheduleLabel(row.schedule_preset) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="next_run_time" label="下次执行" width="160">
          <template #default="{ row }">
            {{ row.next_run_time ? formatTime(row.next_run_time) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="380" fixed="right">
          <template #default="{ row }">
            <div class="operation-btns">
              <el-button 
                v-if="row.status === 'running'"
                type="danger" 
                plain
                @click="handleStop(row)"
              >
                <el-icon><VideoPause /></el-icon>
                停止
              </el-button>
              <el-button v-else class="execute-btn" @click="handleTrigger(row)" :disabled="row.status === 'running'">
                <el-icon><IconVideoPlay /></el-icon>
                执行
              </el-button>
              <el-button @click="handleShowDetails(row)">
                <el-icon><IconView /></el-icon>
                详情
              </el-button>
              <el-button @click="handleEdit(row)" :disabled="row.status === 'running'">
                <el-icon><IconEdit /></el-icon>
                编辑
              </el-button>
              <el-button 
                :type="row.status === 'active' ? 'warning' : 'success'"
                @click="handleToggleStatus(row)"
                :disabled="row.status === 'running'"
              >
                {{ row.status === 'active' ? '暂停' : '启用' }}
              </el-button>
              <el-button type="danger" @click="handleDelete(row)" :disabled="row.status === 'running'">
                <el-icon><IconDelete /></el-icon>
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建/编辑任务对话框 -->
    <el-dialog 
      v-model="taskDialogVisible" 
      :title="isEditing ? '编辑任务' : (activeStep === 0 ? '选择任务类型' : '配置任务')" 
      width="700px"
      :close-on-click-modal="false"
      class="task-dialog"
      @close="taskDialogVisible = false"
    >
      <!-- 步骤1: 选择类型 -->
      <div v-if="activeStep === 0 && !isEditing" class="type-selection">
        <div 
          class="type-card" 
          v-for="type in TASK_TYPES" 
          :key="type.value"
          @click="selectTaskType(type.value)"
        >
          <div class="card-icon" :class="type.value">
            <el-icon>
              <component :is="getTaskIcon(type.value)" />
            </el-icon>
          </div>
          <div class="card-info">
            <div class="card-title">{{ type.label }}</div>
            <div class="card-desc">{{ type.description }}</div>
          </div>
          <el-icon class="arrow-icon"><IconArrowRight /></el-icon>
        </div>
      </div>

      <!-- 步骤2: 配置表单 -->
      <el-form v-else :model="taskForm" :rules="taskRules" ref="taskFormRef" label-width="120px">
        <!-- 基本信息 -->
        <el-divider content-position="left">基本信息</el-divider>
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="taskForm.name" placeholder="请输入任务名称" />
        </el-form-item>
        
        <el-form-item label="任务类型">
           <el-tag :type="getTaskTypeTag(taskForm.task_type)">{{ getTaskTypeLabel(taskForm.task_type) }}</el-tag>
        </el-form-item>
        
        <!-- URL检索/安全检索时显示 -->
        <el-form-item v-if="taskForm.task_type === 'url' || taskForm.task_type === 'security'" label="目标URL" prop="target_url">
          <el-input v-model="taskForm.target_url" placeholder="https://example.com" />
        </el-form-item>
        
        <!-- 全网检索时显示 -->
        <el-form-item v-if="taskForm.task_type === 'keyword'" label="搜索关键词" prop="search_keywords">
          <el-input v-model="taskForm.search_keywords" placeholder="请输入搜索关键词" />
        </el-form-item>
        
        <el-form-item label="任务描述">
          <el-input v-model="taskForm.description" type="textarea" :rows="2" placeholder="可选的任务描述" />
        </el-form-item>

        <!-- 爬取配置 (URL和安全检索显示) -->
        <template v-if="taskForm.task_type === 'url' || taskForm.task_type === 'security'">
          <el-divider content-position="left">爬取配置</el-divider>
          <el-form-item label="爬取模式">
            <el-radio-group v-model="taskForm.crawl_mode">
              <el-radio value="single">单页面</el-radio>
              <el-radio value="recursive">递归爬取</el-radio>
            </el-radio-group>
          </el-form-item>
          
          <template v-if="taskForm.crawl_mode === 'recursive'">
            <el-form-item label="最大深度">
              <el-slider v-model="taskForm.max_depth" :min="1" :max="10" show-input style="width: 400px" />
            </el-form-item>
            <el-form-item label="最大页面数">
              <el-input-number v-model="taskForm.max_pages" :min="1" :max="1000" />
            </el-form-item>
          </template>
        </template>
        
        <!-- 全网检索配置 -->
        <template v-if="taskForm.task_type === 'keyword'">
          <el-divider content-position="left">检索配置</el-divider>
          <el-form-item label="最大结果数">
            <el-input-number v-model="taskForm.max_pages" :min="1" :max="100" />
            <span class="unit">条</span>
          </el-form-item>
        </template>
        
        <!-- 定时配置 (所有类型显示) -->
        <el-divider content-position="left">定时配置</el-divider>
        <el-form-item label="执行周期">
          <el-select v-model="taskForm.schedule_preset" style="width: 200px">
            <el-option v-for="p in SCHEDULE_PRESETS" :key="p.value" :label="p.label" :value="p.value" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="taskForm.schedule_preset === 'custom'" label="Cron表达式">
          <el-input v-model="taskForm.schedule" placeholder="0 0 * * *" style="width: 200px" />
        </el-form-item>

        <!-- URL过滤（仅URL检索和安全检索递归模式时显示） -->
        <template v-if="(taskForm.task_type === 'url' || taskForm.task_type === 'security') && taskForm.crawl_mode === 'recursive'">
          <el-divider content-position="left">URL过滤</el-divider>
          <el-form-item label="URL白名单">
            <el-input 
              v-model="urlIncludeText" 
              type="textarea" 
              :rows="2" 
              placeholder="每行一个规则，支持通配符 *，留空表示不限制" 
            />
          </el-form-item>
          <el-form-item label="URL黑名单">
            <el-input 
              v-model="urlExcludeText" 
              type="textarea" 
              :rows="2" 
              placeholder="每行一个规则，支持通配符 *" 
            />
          </el-form-item>
        </template>

        <!-- 外部链接配置（所有递归模式都可以显示，或仅URL/Security） -->
        <template v-if="(taskForm.task_type === 'url' || taskForm.task_type === 'security') && taskForm.crawl_mode === 'recursive'">
          <el-divider content-position="left">外部链接配置</el-divider>
          <el-form-item label="爬取外部链接">
            <el-switch v-model="taskForm.include_external_links" />
            <span class="hint-text">开启后会爬取页面中的外部链接（友情链接等）</span>
          </el-form-item>
          <el-form-item v-if="taskForm.include_external_links" label="外部链接深度">
            <el-slider v-model="taskForm.external_link_depth" :min="0" :max="5" show-input style="width: 400px" />
            <div class="hint-text">0 = 只爬取外部链接首页，1 = 爬取首页及其子页面，以此类推</div>
          </el-form-item>
        </template>

        <!-- 请求控制（URL和安全检索都显示） -->
        <template v-if="taskForm.task_type === 'url' || taskForm.task_type === 'security'">
          <el-divider content-position="left">请求控制</el-divider>
          <el-form-item label="请求间隔">
            <el-input-number v-model="taskForm.request_interval" :min="100" :max="10000" :step="100" />
            <span class="unit">毫秒</span>
          </el-form-item>
          <el-form-item label="并发数">
            <el-input-number v-model="taskForm.concurrent_requests" :min="1" :max="10" />
          </el-form-item>
        </template>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button v-if="activeStep === 1 && !isEditing" @click="activeStep = 0">上一步</el-button>
          <el-button @click="taskDialogVisible = false">取消</el-button>
          <el-button v-if="activeStep === 1 || isEditing" type="primary" @click="handleSubmitTask" :loading="submitting">
            {{ isEditing ? '保存' : '创建' }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 任务详情对话框 -->
    <el-dialog
      v-model="detailsDialogVisible"
      :title="`任务详情: ${currentTaskDetails?.name || ''}`"
      width="900px"
      :close-on-click-modal="false"
      destroy-on-close
      class="task-details-dialog"
      @close="stopDetailsPolling"
    >
      <div v-if="loadingDetails" class="loading-container">
        <el-icon class="rotating"><Loading /></el-icon>
        <span>正在加载任务详情...</span>
      </div>

      <div v-else-if="currentTaskDetails" class="details-content">
        <!-- 任务基本信息 -->
        <div class="task-info-bar">
          <el-tag :type="getStatusTagType(currentTaskDetails.status)" size="large">
            {{ getStatusLabel(currentTaskDetails.status) }}
          </el-tag>
          <span class="info-divider">|</span>
          <span class="info-label">类型:</span>
          <span>{{ getTaskTypeLabel(currentTaskDetails.task_type) }}</span>
          <span class="info-divider">|</span>
          <span class="info-label">上次执行:</span>
          <span>{{ formatTime(currentTaskDetails.last_run_time) }}</span>
        </div>

        <!-- 安全扫描任务详情 -->
        <div v-if="currentTaskDetails.task_type === 'security'">
          <SecurityDashboard
            :result="securityResult"
            :scanning="currentTaskDetails.status === 'running'"
            :status="securityStatus"
            :accumulated-pages="accumulatedPages"
            :accumulated-issues="accumulatedIssues"
            :accumulated-external-links="accumulatedExternalLinks"
          />
        </div>

        <!-- 普通/URL/关键词任务详情 -->
        <div v-else>
          <SearchProcess
            :steps="searchSteps"
            :progress="searchProgress"
            :loading="currentTaskDetails.status === 'running'"
            :progress-text="searchProgressText"
          />
          
          <!-- 如果有历史记录，显示简要统计 -->
          <div v-if="latestHistory" class="history-summary">
            <div class="summary-item">
              <div class="label">已爬取页面</div>
              <div class="value">{{ latestHistory.pages_crawled }}</div>
            </div>
            <div class="summary-item">
              <div class="label">新建文档</div>
              <div class="value">{{ latestHistory.documents_created }}</div>
            </div>
            <div class="summary-item">
              <div class="label">更新文档</div>
              <div class="value">{{ latestHistory.documents_updated }}</div>
            </div>
            <div class="summary-item">
              <div class="label">耗时</div>
              <div class="value">{{ latestHistory.duration_seconds?.toFixed(1) || '-' }}s</div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="detailsDialogVisible = false">关闭</el-button>
        <el-button 
          type="primary" 
          @click="handleRefreshDetails" 
          :loading="loadingDetails"
          v-if="currentTaskDetails?.status === 'running'"
        >
          刷新状态
        </el-button>
      </template>
    </el-dialog>

    <!-- 全局配置对话框 -->

    <el-dialog 
      v-model="configDialogVisible" 
      title="全局默认配置" 
      width="780px"
      :close-on-click-modal="false"
      class="config-dialog"
    >
      <el-form :model="globalConfig" label-position="top">
        <div class="config-container">
          <!-- 左侧：基础策略 -->
          <div class="config-section">
            <div class="section-header">
              <el-icon><IconOperation /></el-icon>
              <span>基础策略</span>
            </div>
            <div class="section-content">
              <el-form-item label="默认爬取模式">
                <div class="mode-selector">
                  <div 
                    class="mode-item" 
                    :class="{ active: globalConfig.default_crawl_mode === 'single' }"
                    @click="globalConfig.default_crawl_mode = 'single'"
                  >
                    <el-icon><IconDocument /></el-icon>
                    <span>单页面</span>
                  </div>
                  <div 
                    class="mode-item" 
                    :class="{ active: globalConfig.default_crawl_mode === 'recursive' }"
                    @click="globalConfig.default_crawl_mode = 'recursive'"
                  >
                    <el-icon><IconCopyDocument /></el-icon>
                    <span>递归爬取</span>
                  </div>
                </div>
              </el-form-item>
              
              <div class="form-grid">
                <el-form-item label="最大深度">
                  <el-input 
                    v-model.number="globalConfig.default_max_depth" 
                    type="number" 
                    :min="1" 
                    :max="10" 
                    style="width: 100%" 
                  />
                </el-form-item>
                <el-form-item label="最大页面数">
                  <el-input 
                    v-model.number="globalConfig.default_max_pages" 
                    type="number" 
                    :min="1" 
                    :max="1000" 
                    step="10" 
                    style="width: 100%" 
                  />
                </el-form-item>
              </div>
            </div>
          </div>

          <!-- 右侧布局：上部性能，下部外链 -->
          <div class="config-right-col">
            <div class="config-section">
              <div class="section-header">
                <el-icon><IconTimer /></el-icon>
                <span>性能控制</span>
              </div>
              <div class="section-content">
                <el-form-item label="请求间隔">
                  <el-input 
                    v-model.number="globalConfig.default_request_interval" 
                    type="number" 
                    :min="100" 
                    :max="10000" 
                    :step="100" 
                    style="width: 100%" 
                  >
                    <template #append>ms</template>
                  </el-input>
                </el-form-item>
                <el-form-item label="并发数">
                  <el-slider 
                    v-model="globalConfig.default_concurrent_requests" 
                    :min="1" 
                    :max="10" 
                    show-stops
                    style="width: 200px; margin-left: 10px;" 
                  />
                </el-form-item>
              </div>
            </div>

            <div class="config-section">
              <div class="section-header">
                <el-icon><IconLink /></el-icon>
                <span>外部链接</span>
              </div>
              <div class="section-content">
                <div class="switch-row">
                  <span class="label">爬取外部链接</span>
                  <el-switch 
                    v-model="globalConfig.default_include_external_links"
                    inline-prompt
                    active-text="开启"
                    inactive-text="关闭"
                  />
                </div>
                
                <transition name="el-zoom-in-top">
                  <div v-if="globalConfig.default_include_external_links" class="depth-control">
                    <div class="depth-label">
                      <span>外链深度: {{ globalConfig.default_external_link_depth }}</span>
                      <el-tag size="small" type="info">{{ globalConfig.default_external_link_depth === 0 ? '仅首页' : `首页 + ${globalConfig.default_external_link_depth}层` }}</el-tag>
                    </div>
                    <el-slider 
                      v-model="globalConfig.default_external_link_depth" 
                      :min="0" 
                      :max="5"
                    />
                  </div>
                </transition>
              </div>
            </div>
          </div>
          -->
        </div>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="configDialogVisible = false" class="cancel-btn">取消</el-button>
          <el-button type="primary" @click="handleSaveConfig" :loading="savingConfig" class="save-btn">
            <el-icon><IconCheck /></el-icon>
            保存配置
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox, FormInstance } from 'element-plus'
import { Plus as IconPlus, Setting as IconSetting, Refresh as IconRefresh, VideoPlay as IconVideoPlay, Edit as IconEdit, Delete as IconDelete, Link as IconLink, Lock as IconLock, ArrowRight as IconArrowRight, Search as IconSearch, Operation as IconOperation, Document as IconDocument, CopyDocument as IconCopyDocument, Timer as IconTimer, Check as IconCheck } from '@element-plus/icons-vue'
import {
  getTasks,
  createTask,
  updateTask,
  deleteTask,
  updateTaskStatus,

  triggerTask,
  stopTask,
  getGlobalConfig,
  updateGlobalConfig,
  CrawlerTaskConfig,
  CreateTaskRequest,
  GlobalConfig,
  SCHEDULE_PRESETS,
  TASK_STATUSES,
  TASK_TYPES,
  getHistory as getHistoryList,
  CrawlHistory as TaskHistory,
  CrawlerTaskConfig as CrawlerTask
} from '@/api/crawlerManagement'
import { getSecurityScanStatus } from '@/api/query'
import type { SecurityScanStatusResponse, SecurityScanResultData, SecurityIssueItem, ExternalLinkItem } from '@/api/query'
import { View as IconView, Loading, VideoPause } from '@element-plus/icons-vue'

// 引入新组件
import SearchProcess, { SearchStep } from '@/components/SearchProcess.vue'
import SecurityDashboard from '@/components/SecurityDashboard.vue'

// 状态
const loading = ref(false)
const tasks = ref<CrawlerTaskConfig[]>([])
const statusFilter = ref('')
const pollingTimer = ref<NodeJS.Timeout | null>(null)

// 任务表单
const taskDialogVisible = ref(false)
// 详情对话框状态
const detailsDialogVisible = ref(false)
const loadingDetails = ref(false)
const currentTaskDetails = ref<CrawlerTask | null>(null)
const latestHistory = ref<TaskHistory | null>(null)
const detailsPollingTimer = ref<NodeJS.Timeout | null>(null) // 任务详情轮询定时器

// 安全扫描详情状态
const securityResult = ref<SecurityScanResultData | null>(null)
const securityStatus = ref<SecurityScanStatusResponse | null>(null)
const accumulatedPages = ref<string[]>([])
const accumulatedIssues = ref<SecurityIssueItem[]>([])
const accumulatedExternalLinks = ref<ExternalLinkItem[]>([])

// 搜索/爬取过程状态
const searchSteps = ref<SearchStep[]>([])
const searchProgress = ref(0)
const searchProgressText = ref('')
const pollingStartTime = ref<number>(0) // 轮询开始时间戳，用于模拟进度

// 获取详情
const handleShowDetails = async (task: CrawlerTaskConfig) => {
  // 先停止可能存在的旧轮询
  stopDetailsPolling()
  
  // @ts-ignore
  currentTaskDetails.value = task
  detailsDialogVisible.value = true
  loadingDetails.value = true
  
  try {
    // 1. 获取该任务最新的历史记录
    const historyRes = await getHistoryList({
      task_id: task.id,
      page: 1,
      page_size: 1
    })
    
    if (historyRes.items && historyRes.items.length > 0) {
      latestHistory.value = historyRes.items[0]
    } else {
      latestHistory.value = null
    }

    // 2. 根据任务类型初始化视图
    if (task.task_type === 'security') {
      await initSecurityDetails(task)
    } else {
      updateSearchProcessDisplay(task)
    }
    
    // 3. 如果任务正在运行，启动轮询实时更新进度
    if (task.status === 'running') {
      startDetailsPolling()
    }
  } catch (error) {
    console.error('获取任务详情失败:', error)
    ElMessage.error('获取任务详情失败')
  } finally {
    loadingDetails.value = false
  }
}

const handleRefreshDetails = async () => {
  if (currentTaskDetails.value) {
    await handleShowDetails(currentTaskDetails.value)
  }
}

// 启动任务详情轮询（用于运行中的任务）
const startDetailsPolling = () => {
  stopDetailsPolling() // 先停止已有的轮询
  
  detailsPollingTimer.value = setInterval(async () => {
    if (!currentTaskDetails.value || !detailsDialogVisible.value) {
      stopDetailsPolling()
      return
    }
    
    try {
      // 重新获取历史记录
      const historyRes = await getHistoryList({
        task_id: currentTaskDetails.value.id,
        page: 1,
        page_size: 1
      })
      
      if (historyRes.items && historyRes.items.length > 0) {
        latestHistory.value = historyRes.items[0]
        
        // 更新任务状态（从最新历史记录）
        if (latestHistory.value.status === 'completed' || latestHistory.value.status === 'failed') {
          // 任务已完成，停止轮询并更新任务状态
          currentTaskDetails.value = { 
            ...currentTaskDetails.value, 
            status: latestHistory.value.status === 'completed' ? 'active' : 'failed' 
          } as any
          stopDetailsPolling()
        }
      }
      
      // 更新显示
      if (currentTaskDetails.value) {
        if (currentTaskDetails.value.task_type === 'keyword') {
          updateKeywordTaskProcess(currentTaskDetails.value)
        } else if (currentTaskDetails.value.task_type !== 'security') {
          updateSearchProcessDisplay(currentTaskDetails.value)
        }
      }
    } catch (error) {
      console.error('轮询任务详情失败:', error)
    }
  }, 3000) // 每3秒刷新一次
}

// 停止任务详情轮询
const stopDetailsPolling = () => {
  if (detailsPollingTimer.value) {
    clearInterval(detailsPollingTimer.value)
    detailsPollingTimer.value = null
  }
}

// 初始化安全任务详情
const initSecurityDetails = async (task: CrawlerTaskConfig) => {
  // 重置状态
  securityResult.value = null
  securityStatus.value = null
  accumulatedPages.value = []
  accumulatedIssues.value = []
  accumulatedExternalLinks.value = []

  // 如果任务正在运行，尝试获取实时状态
  if (task.status === 'running') {
    try {
      const status = await getSecurityScanStatus(task.id)
      securityStatus.value = status
      if (status.result) {
        securityResult.value = status.result
      }
      
      // 更新累计数据
      if (status.latest_issues) accumulatedIssues.value = status.latest_issues
      if (status.latest_external_links) accumulatedExternalLinks.value = status.latest_external_links
      
      // 优先使用后端返回的已扫描列表
      if (status.scanned_pages_list && status.scanned_pages_list.length > 0) {
        accumulatedPages.value = status.scanned_pages_list
      } else if (status.pages_scanned > 0 && accumulatedPages.value.length === 0) {
        // 兼容旧逻辑
        accumulatedPages.value = Array(status.pages_scanned).fill('Running scan...')
      }
    } catch (e) {
      console.warn('获取实时安全扫描状态失败:', e)
    }
  } 
}

// 更新搜索/爬取过程显示
const updateSearchProcessDisplay = (task: CrawlerTaskConfig) => {
  // 关键词搜索任务的特殊处理
  if (task.task_type === 'keyword') {
    updateKeywordTaskProcess(task)
    return
  }

  // 普通URL爬取任务
  searchProgress.value = 0
  searchProgressText.value = ''
  
  if (task.status === 'running') {
    // 运行中
    searchSteps.value = [
      { title: '任务初始化', status: 'completed' },
      { title: '爬取网页', status: 'active', description: '正在抓取目标及其子页面...' },
      { title: '解析内容', status: 'pending' },
      { title: '生成文档', status: 'pending' },
      { title: '存入知识库', status: 'pending' }
    ]
    searchProgress.value = 60 // 模拟进度
    searchProgressText.value = '正在执行爬取任务...'
  } else if (latestHistory.value) {
    // 已完成
    const isSuccess = latestHistory.value.status === 'completed'
    searchSteps.value = [
      { title: '任务初始化', status: 'completed' },
      { title: '爬取网页', status: 'completed', details: [`爬取 ${latestHistory.value.pages_crawled} 个页面`] },
      { title: '解析内容', status: 'completed' },
      { title: '生成文档', status: 'completed', details: [`生成 ${latestHistory.value.documents_created} 个文档`] },
      { title: '存入知识库', status: isSuccess ? 'completed' : 'active', description: isSuccess ? '完成' : '部分失败' }
    ]
    searchProgress.value = 100
    searchProgressText.value = isSuccess ? '任务执行完成' : `任务结束: ${latestHistory.value.status}`
  } else {
    // 无状态/新建
     searchSteps.value = [
      { title: '任务就绪', status: 'pending', description: '等待执行' }
    ]
  }
}

// 关键词任务过程可视化逻辑
const updateKeywordTaskProcess = (task: CrawlerTaskConfig) => {
  // 基础步骤定义
  const steps: SearchStep[] = [
    { title: '搜索关键词', status: 'pending', description: `搜索: "${task.search_keywords}"` },
    { title: '解析搜索结果', status: 'pending' },
    { title: '生成种子URL', status: 'pending' },
    { title: '深度爬取', status: 'pending' },
    { title: '知识库入库', status: 'pending' }
  ]

  if (task.status === 'running') {
    searchProgressText.value = '正在执行全网检索...'
    
    // 从历史记录中获取已爬取页面数
    const pagesCrawled = latestHistory.value?.pages_crawled || 0
    const maxPages = task.max_pages || 50 // 使用任务配置的最大页数
    
    // 判断是否已经进入爬取阶段
    let isCrawling = pagesCrawled > 0
    
    // 步骤1: 搜索
    steps[0].status = 'completed'
    
    // 步骤2 & 3: 解析与种子
    steps[1].status = 'completed'
    steps[2].status = 'completed'
    steps[2].details = isCrawling ? ['已获取种子URL'] : ['正在搜索...']

    // 步骤4: 深度爬取
    if (isCrawling) {
      steps[3].status = 'active'
      steps[3].description = `正在爬取网页... (已爬取 ${pagesCrawled} 页)`
      // 根据实际进度计算：搜索占20%，爬取占50%
      const crawlProgressRatio = Math.min(pagesCrawled / maxPages, 1)
      searchProgress.value = Math.round(20 + crawlProgressRatio * 50)
    } else {
      steps[3].status = 'active'
      steps[3].description = '正在初始化爬虫...'
      searchProgress.value = 15
    }

    // 步骤5: 入库
    steps[4].status = 'pending'
    searchProgressText.value = `正在执行全网检索... (${pagesCrawled}/${maxPages}页)`

  } else if (task.status === 'completed' || task.status === 'failed') {
    // 完成状态
    const isSuccess = task.status === 'completed'
    searchProgress.value = isSuccess ? 100 : 80
    searchProgressText.value = isSuccess ? '检索完成' : '任务失败'

    steps[0].status = 'completed'
    steps[1].status = 'completed'
    steps[2].status = 'completed'
    
    steps[3].status = isSuccess ? 'completed' : 'active' // failed显示active(其实是红叉，但组件只支持computed/active/pending)
    if (latestHistory.value) {
      steps[3].details = [`共爬取 ${latestHistory.value.pages_crawled} 个页面`]
    }
    
    steps[4].status = isSuccess ? 'completed' : 'pending'
    steps[4].description = isSuccess ? '已存入知识库' : '入库失败'
  } else {
    // 初始状态
    searchProgress.value = 0
    searchProgressText.value = '等待执行'
  }

  searchSteps.value = steps
}

const isEditing = ref(false)
const editingTaskId = ref('')
const submitting = ref(false)
const activeStep = ref(0) // 0: select type, 1: configure
const taskFormRef = ref<FormInstance>()
const taskForm = ref<CreateTaskRequest>({
  name: '',
  task_type: 'url',
  target_url: '',
  search_keywords: '',
  description: '',
  crawl_mode: 'recursive',
  max_depth: 3,
  max_pages: 50,
  url_include_patterns: [],
  url_exclude_patterns: [],
  request_interval: 1000,
  concurrent_requests: 1,
  include_external_links: true,
  external_link_depth: 0,
  schedule_preset: 'none',
  schedule: ''
})

// URL过滤文本（用于textarea）
const urlIncludeText = ref('')
const urlExcludeText = ref('')

// 表单验证规则
const taskRules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_type: [{ required: true, message: '请选择任务类型', trigger: 'change' }],
  target_url: [
    { 
    validator: (rule: any, value: string, callback: any) => {
        if (taskForm.value.task_type === 'url' || taskForm.value.task_type === 'security') {
          if (!value) {
            callback(new Error('请输入目标URL'))
          } else if (!/^https?:\/\/.+/.test(value)) {
            callback(new Error('URL格式不正确'))
          } else {
            callback()
          }
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  search_keywords: [
    {
      validator: (rule: any, value: string, callback: any) => {
        if (taskForm.value.task_type === 'keyword' && !value?.trim()) {
          callback(new Error('请输入搜索关键词'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

// 全局配置
const configDialogVisible = ref(false)
const savingConfig = ref(false)
const globalConfig = ref<GlobalConfig>({
  default_crawl_mode: 'recursive',
  default_max_depth: 3,
  default_max_pages: 50,
  default_request_interval: 1000,
  default_concurrent_requests: 1,
  default_include_external_links: true,
  default_external_link_depth: 0,
  default_url_exclude_patterns: []
})

// 辅助函数
const getStatusLabel = (status: string) => {
  const labels: Record<string, string> = {
    active: '活跃',
    paused: '暂停',
    running: '运行中',
    failed: '失败'
  }
  return labels[status] || status
}

const getStatusTagType = (status: string) => {
  const types: Record<string, any> = {
    active: 'success',
    paused: 'warning',
    running: 'primary',
    failed: 'danger'
  }
  return types[status] || 'info'
}

const getScheduleLabel = (preset?: string) => {
  if (!preset || preset === 'none') return '不定时'
  const found = SCHEDULE_PRESETS.find(p => p.value === preset)
  return found?.label || preset
}

const truncateUrl = (url: string, maxLen = 50) => {
  if (!url) return ''
  return url.length > maxLen ? url.substring(0, maxLen) + '...' : url
}

const formatTime = (time: string | undefined | null) => {
  if (!time) return ''
  return new Date(time).toLocaleString('zh-CN')
}

// 轮询控制
const startPolling = () => {
  if (pollingTimer.value) clearTimeout(pollingTimer.value)
  pollingTimer.value = setTimeout(() => loadTasks(true), 3000)
}

const stopPolling = () => {
  if (pollingTimer.value) {
    clearTimeout(pollingTimer.value)
    pollingTimer.value = null
  }
}

// 加载任务列表
const loadTasks = async (silent = false) => {
  if (!silent) loading.value = true
  try {
    const res = await getTasks({ status: statusFilter.value || undefined })
    tasks.value = res.tasks
    
    // 检查是否有运行中的任务，如果有则开启轮询
    const hasRunning = tasks.value.some(t => t.status === 'running')
    if (hasRunning) {
      startPolling()
    } else {
      stopPolling()
    }

    // 如果详情对话框打开，更新当前任务详情
    if (detailsDialogVisible.value && currentTaskDetails.value) {
      const currentTask = tasks.value.find(t => t.id === currentTaskDetails.value?.id)
      if (currentTask) {
        currentTaskDetails.value = currentTask
        // 更新显示
        if (currentTask.task_type === 'security') {
          // 安全任务单独处理
          initSecurityDetails(currentTask)
        } else {
          // 普通/关键词任务更新过程
          updateSearchProcessDisplay(currentTask)
        }
      }
    }
  } catch (error) {
    console.error('加载任务失败:', error)
    if (!silent) ElMessage.error('加载任务列表失败')
  } finally {
    if (!silent) loading.value = false
  }
}

// 创建任务
const handleCreate = () => {
  isEditing.value = false
  editingTaskId.value = ''
  activeStep.value = 0
  taskForm.value = {
    name: '',
    task_type: 'url',
    target_url: '',
    search_keywords: '',
    description: '',
    crawl_mode: globalConfig.value.default_crawl_mode as 'single' | 'recursive',
    max_depth: globalConfig.value.default_max_depth,
    max_pages: globalConfig.value.default_max_pages,
    url_include_patterns: [],
    url_exclude_patterns: [],
    request_interval: globalConfig.value.default_request_interval,
    concurrent_requests: globalConfig.value.default_concurrent_requests,
    include_external_links: globalConfig.value.default_include_external_links ?? true,
    external_link_depth: globalConfig.value.default_external_link_depth ?? 0,
    schedule_preset: 'none',
    schedule: ''
  }
  urlIncludeText.value = ''
  urlExcludeText.value = ''
  taskDialogVisible.value = true
}

// 选择任务类型
const selectTaskType = (type: string) => {
  taskForm.value.task_type = type as any
  activeStep.value = 1
  
  if (type === 'keyword') {
    taskForm.value.max_pages = 10
    taskForm.value.crawl_mode = 'single'
  } else if (type === 'security') {
    taskForm.value.max_pages = 50
    taskForm.value.crawl_mode = 'recursive'
  } else {
    taskForm.value.max_pages = globalConfig.value.default_max_pages
    taskForm.value.crawl_mode = globalConfig.value.default_crawl_mode as 'single' | 'recursive'
  }
}

const getTaskTypeLabel = (type?: string) => {
  const t = TASK_TYPES.find(item => item.value === type)
  return t ? t.label : type
}

const getTaskTypeTag = (type?: string) => {
  if (type === 'url') return 'primary'
  if (type === 'keyword') return 'warning'
  if (type === 'security') return 'danger'
  return 'info'
}

const getTaskIcon = (type: string) => {
  if (type === 'url') return IconLink
  if (type === 'keyword') return IconSearch
  if (type === 'security') return IconLock
  return IconLink
}

// 编辑任务
const handleEdit = (task: CrawlerTaskConfig) => {
  isEditing.value = true
  editingTaskId.value = task.id
  activeStep.value = 1
  taskForm.value = {
    name: task.name,
    task_type: task.task_type || 'url',
    target_url: task.target_url,
    search_keywords: task.search_keywords,
    description: task.description,
    crawl_mode: task.crawl_mode,
    max_depth: task.max_depth,
    max_pages: task.max_pages,
    url_include_patterns: task.url_include_patterns,
    url_exclude_patterns: task.url_exclude_patterns,
    request_interval: task.request_interval,
    concurrent_requests: task.concurrent_requests,
    include_external_links: task.include_external_links ?? true,
    external_link_depth: task.external_link_depth ?? 0,
    schedule_preset: task.schedule_preset,
    schedule: task.schedule
  }
  urlIncludeText.value = task.url_include_patterns.join('\n')
  urlExcludeText.value = task.url_exclude_patterns.join('\n')
  taskDialogVisible.value = true
}

// 提交任务
const handleSubmitTask = async () => {
  if (!taskFormRef.value) {
    console.error('Form reference is missing')
    return
  }
  
  try {
    await taskFormRef.value.validate(async (valid, fields) => {
      if (!valid) {
        console.warn('Validation failed', fields)
        // 显示第一个错误
        const firstField = Object.keys(fields || {})[0]
        if (firstField && fields) {
           ElMessage.warning(`请检查输入: ${fields[firstField][0].message}`)
        }
        return
      }
      
      submitting.value = true
      try {
        // 处理URL过滤规则
        const data = {
          ...taskForm.value,
          url_include_patterns: urlIncludeText.value ? urlIncludeText.value.split('\n').filter(s => s.trim()) : [],
          url_exclude_patterns: urlExcludeText.value ? urlExcludeText.value.split('\n').filter(s => s.trim()) : []
        }
        
        if (isEditing.value) {
          await updateTask(editingTaskId.value, data)
          ElMessage.success('任务更新成功')
        } else {
          await createTask(data)
          ElMessage.success('任务创建成功')
        }
        
        taskDialogVisible.value = false
        await loadTasks()
      } catch (error: any) {
        console.error('Task save failed', error)
        ElMessage.error(error.response?.data?.detail || '操作失败')
      } finally {
        submitting.value = false
      }
    })
  } catch (err) {
    console.error('Validation error', err)
  }
}

// 删除任务
const handleDelete = async (task: CrawlerTaskConfig) => {
  try {
    await ElMessageBox.confirm(`确定要删除任务 "${task.name}" 吗？`, '确认删除', {
      type: 'warning'
    })
    
    await deleteTask(task.id)
    ElMessage.success('任务已删除')
    await loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 切换状态
const handleToggleStatus = async (task: CrawlerTaskConfig) => {
  const newStatus = task.status === 'active' ? 'paused' : 'active'
  try {
    await updateTaskStatus(task.id, { status: newStatus })
    ElMessage.success(newStatus === 'active' ? '任务已启用' : '任务已暂停')
    await loadTasks()
  } catch (error) {
    ElMessage.error('状态更新失败')
  }
}

// 触发执行
const handleTrigger = async (task: CrawlerTaskConfig) => {
  try {
    await triggerTask(task.id)
    ElMessage.success('任务已触发执行')
    
    // 乐观更新：立即在前端设置为运行中，提供即时反馈
    task.status = 'running'
    
    // 立即刷新一次（虽然上面已经修改了本地状态，但为了保险起见还是刷一下）
    // 注意：这里可能会暂时覆盖掉我们的乐观更新，所以可以稍微延时一点，或者依赖轮询
    // 实际上，如果后端响应够快，loadTasks会返回running。如果后端慢，loadTasks可能会返回active。
    // 为了更好的体验，我们在下一次成功轮询前保持手动设置的running状态
    
    // 开启轮询检查真实状态
    startPolling()
    
    // 自动打开详情页面以便用户看到执行过程
    await handleShowDetails(task)
    
    // 强制几次检查，确保后端状态同步后我们能捕获到
    setTimeout(() => loadTasks(true), 1000)
    setTimeout(() => loadTasks(true), 3000)
    setTimeout(() => loadTasks(true), 3000)
  } catch (error) {
    ElMessage.error('触发失败')
  }
}

// 停止任务
const handleStop = async (task: CrawlerTaskConfig) => {
  try {
    await stopTask(task.id)
    ElMessage.success('已发送停止请求')
    // 乐观更新状态，避免用户重复点击
    task.status = 'stopping'
    // 稍后刷新状态
    setTimeout(() => loadTasks(true), 1000)
  } catch (error) {
    console.error('停止任务失败:', error)
    ElMessage.error('停止任务失败')
  }
}

// 打开全局配置
const handleOpenConfig = async () => {
  try {
    const config = await getGlobalConfig()
    globalConfig.value = config
    configDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取配置失败')
  }
}

// 保存全局配置
const handleSaveConfig = async () => {
  savingConfig.value = true
  try {
    await updateGlobalConfig(globalConfig.value)
    ElMessage.success('配置已保存')
    configDialogVisible.value = false
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    savingConfig.value = false
  }
}

import { onBeforeUnmount } from 'vue'

// 初始化
onMounted(async () => {
  await loadTasks()
  try {
    const config = await getGlobalConfig()
    globalConfig.value = config
  } catch (error) {
    console.error('获取全局配置失败:', error)
  }
})

// 清理定时器
onBeforeUnmount(() => {
  stopPolling()
})
</script>

<style scoped lang="scss">
.crawler-page {
  padding: 20px;
  
  .header-card {
    margin-bottom: 20px;
  }
  
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .header-left {
      .page-title {
        display: flex;
        align-items: center;
        gap: 8px;
        margin: 0 0 8px 0;
        font-size: 20px;
        font-weight: 600;
      }
      
      .page-desc {
        margin: 0;
        color: #666;
        font-size: 14px;
      }
    }
    
    .header-right {
      display: flex;
      gap: 12px;
    }
  }
  
  .list-card {
    .filter-bar {
      display: flex;
      gap: 12px;
      margin-bottom: 16px;
    }
    
    .task-name {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
    .url-link {
      max-width: 200px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
  
  .unit {
    margin-left: 8px;
    color: #666;
  }
  
  .hint-text {
    margin-left: 12px;
    font-size: 12px;
    color: #909399;
  }
  
  .type-hint {
    margin-top: 4px;
    font-size: 12px;
    color: #909399;
  }
  
  .keyword-text {
    color: #e6a23c;
    font-weight: 500;
  }
}
  .type-selection {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    padding: 10px 0;
  }
  
  .type-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 24px 16px;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    position: relative;
    text-align: center;
    
    &:hover {
      border-color: #409eff;
      box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
      transform: translateY(-2px);
      
      .arrow-icon {
        opacity: 1;
        transform: translateX(4px);
      }
    }
    
    .card-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      margin-bottom: 16px;
      
      &.url { background: #ecf5ff; color: #409eff; }
      &.keyword { background: #fdf6ec; color: #e6a23c; }
      &.security { background: #fef0f0; color: #f56c6c; }
    }
    
    .card-info {
      .card-title {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 8px;
      }
      .card-desc {
        font-size: 13px;
        color: #909399;
        line-height: 1.4;
      }
    }
    
    .arrow-icon {
      position: absolute;
      right: 12px;
      top: 50%;
      margin-top: -8px;
      opacity: 0;
      transition: all 0.3s;
      color: #c0c4cc;
    }
  }

  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
  }

  // 全局配置对话框样式优化
  .config-dialog {
    border-radius: 8px;
    
    :deep(.el-dialog__header) {
      margin: 0;
      padding: 20px 24px;
      border-bottom: 1px solid #f0f2f5;
      
      .el-dialog__title {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
      }
    }
    
    :deep(.el-dialog__body) {
      padding: 24px;
      background-color: #f5f7fa; // 浅灰背景让卡片突出
    }
    
    :deep(.el-dialog__footer) {
      padding: 16px 24px;
      border-top: 1px solid #f0f2f5;
      background-color: white;
    }
  }

  .config-container {
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: 20px;
  }
  
  .config-right-col {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }
  
  .config-section {
    background: white;
    border-radius: 12px;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
    overflow: hidden;
    height: fit-content;
    
    .section-header {
      padding: 12px 16px;
      border-bottom: 1px solid #f0f2f5;
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 15px;
      font-weight: 600;
      color: #303133;
      background-color: #fff;
      
      .el-icon {
        color: #409eff;
        font-size: 18px;
      }
    }
    
    .section-content {
      padding: 20px;
    }
  }
  
  // 爬取模式选择器
  .mode-selector {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    width: 100%;
    
    .mode-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 16px 8px;
      border: 1px solid #dcdfe6;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s;
      
      .el-icon {
        font-size: 24px;
        color: #909399;
      }
      
      span {
        font-size: 13px;
        color: #606266;
      }
      
      &:hover {
        border-color: #c6e2ff;
        background-color: #ecf5ff;
        
        .el-icon { color: #409eff; }
      }
      
      &.active {
        border-color: #409eff;
        background-color: #ecf5ff;
        
        .el-icon { color: #409eff; }
        span { 
          color: #409eff; 
          font-weight: 500;
        }
      }
    }
  }
  
  .form-grid {
    display: flex;
    flex-direction: column;
    gap: 0;
    margin-top: 10px;
  }

  .switch-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    
    .label {
      font-size: 14px;
      color: #606266;
    }
  }
  
  .depth-control {
    background-color: #f5f7fa;
    border-radius: 8px;
    padding: 12px 16px;
    
    .depth-label {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
      font-size: 13px;
      color: #606266;
    }
  }
  
  .unit-text {
    margin-left: 8px;
    color: #909399;
    font-size: 12px;
  }
  
  .dialog-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    
    .cancel-btn, .save-btn {
      padding: 9px 20px;
      border-radius: 6px;
    }
  }

  /* 任务详情对话框样式 */
  .task-info-bar {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    padding: 12px;
    background-color: #f5f7fa;
    border-radius: 8px;
    
    .info-divider {
      color: #dcdfe6;
    }
    
    .info-label {
      color: #909399;
    }
  }
  
  .history-summary {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-top: 24px;
    padding: 16px;
    border: 1px solid #dcdfe6;
    border-radius: 8px;
    
    .summary-item {
      text-align: center;
      
      .label {
        font-size: 12px;
        color: #909399;
        margin-bottom: 4px;
      }
      
      .value {
        font-size: 18px;
        font-weight: 600;
        color: #303133;
      }
    }
  }
  
  .loading-container {
    padding: 40px;
    text-align: center;
    color: #909399;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    
    .rotating {
      animation: rotate 1.5s linear infinite;
      font-size: 24px;
    }
  }
  
  .details-content {
    min-height: 300px;
  }
  
  @keyframes rotate {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }

  .operation-btns {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .el-button + .el-button {
      margin-left: 0;
    }
  }

  .execute-btn, .execute-btn:focus {
    background-color: #ffffff !important;
    color: #409eff !important;
    border-color: #409eff !important;
  }

  .execute-btn:hover {
    background-color: #ecf5ff !important;
    color: #409eff !important;
    border-color: #409eff !important;
  }
</style>
