<template>
  <div class="query-page">
    <!-- 主搜索区域 -->
    <div class="search-container">
      <div class="search-header">
        <div class="header-icon">
          <el-icon><Compass /></el-icon>
        </div>
        <h1 class="search-title">Hi —</h1>
        <p class="search-subtitle">开始您的知识检索之旅</p>
      </div>

      <!-- Gemini风格大搜索框 -->
      <div class="search-box-wrapper">
        <div class="main-search-box">
          <input
            v-model="form.query"
            type="text"
            class="search-input"
            placeholder="请输入关键词或完整URL..."
            @keyup.enter="handleQuery"
          />
          <el-button 
            class="search-submit-btn" 
            type="primary" 
            :icon="Position" 
            circle
            @click="handleQuery"
            :loading="loading || isPreviewing"
          />
        </div>
        
        <!-- 工具栏 -->
        <div class="search-toolbar">
          <div class="toolbar-left">
            <el-button text class="toolbar-btn">
              <el-icon><Setting /></el-icon>
              <span>工具</span>
            </el-button>
            <el-button text class="toolbar-btn" @click="loginDialogVisible = true">
              <el-icon><User /></el-icon>
              <span>媒体账号</span>
            </el-button>
          </div>
          <div class="toolbar-right">
            <el-tag size="small" :type="getSourceTypeTagType(form.sourceType)">
              {{ getSourceFilterLabel(form.sourceType) }}
            </el-tag>
            <el-button text class="toolbar-btn">
              <el-icon><Microphone /></el-icon>
            </el-button>
          </div>
        </div>

        <!-- 提示信息 -->
        <div v-if="inputTypeHint" class="input-hint">
          <el-icon><InfoFilled /></el-icon>
          <span>{{ inputTypeHint }}</span>
        </div>
      </div>

      <!-- 快捷操作按钮 -->
      <div class="quick-actions">
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '关键词检索' }" @click="setQuickQuery('关键词检索')">
          <el-icon><Edit /></el-icon>
          <span>关键词检索</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === 'URL爬取' }" @click="setQuickQuery('URL爬取')">
          <el-icon><Link /></el-icon>
          <span>URL爬取</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '安全信息检索' }" @click="setQuickQuery('安全信息检索')">
          <el-icon><Warning /></el-icon>
          <span>安全信息检索</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '媒体检索' }" @click="setQuickQuery('媒体检索')">
          <el-icon><Monitor /></el-icon>
          <span>媒体检索</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '创建爬虫任务' }" @click="setQuickQuery('创建爬虫任务')">
          <el-icon><VideoCamera /></el-icon>
          <span>创建爬虫任务</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '查看知识库' }" @click="setQuickQuery('查看知识库')">
          <el-icon><Reading /></el-icon>
          <span>查看知识库</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '重置搜索' }" @click="handleReset">
          <el-icon><RefreshRight /></el-icon>
          <span>重置搜索</span>
        </el-button>
        <el-button class="action-btn" :class="{ selected: selectedQuickAction === '查看历史' }" @click="setQuickQuery('查看历史')">
          <el-icon><Clock /></el-icon>
          <span>查看历史</span>
        </el-button>
      </div>
    </div>

    <!-- 预览/采集对话框 -->
    <el-dialog 
      v-model="showPreview" 
      :title="crawling ? '正在采集' : '爬取预览'" 
      width="800px"
      :close-on-click-modal="false"
    >
      <!-- 采集中：只显示进度信息 -->
      <div v-if="crawling" class="crawling-container">
        <div class="crawling-header">
          <el-icon class="crawling-icon rotating"><Loading /></el-icon>
          <h3>正在采集中...</h3>
        </div>
        
        <div class="crawling-stats">
          <div class="stat-card">
            <div class="stat-number">{{ crawlProgress.pages_crawled }}</div>
            <div class="stat-label">已爬取页面</div>
          </div>
          <div class="stat-card">
            <div class="stat-number">{{ crawlProgress.documents_created }}</div>
            <div class="stat-label">新建文档</div>
          </div>
          <div class="stat-card">
            <div class="stat-number">{{ crawlProgress.documents_updated }}</div>
            <div class="stat-label">更新文档</div>
          </div>
          <div class="stat-card">
            <div class="stat-number">{{ crawlProgress.documents_skipped }}</div>
            <div class="stat-label">跳过(无变化)</div>
          </div>
        </div>
        
        <div v-if="crawlProgress.current_url" class="crawling-current">
          <div class="current-label">当前状态：</div>
          <div class="current-url" :title="crawlProgress.current_url">
            {{ crawlProgress.current_url }}
          </div>
        </div>
        
        <div class="crawling-tip">
          <el-icon><InfoFilled /></el-icon>
          <span>采集过程中请勿关闭此窗口，您可以随时点击下方按钮停止采集</span>
        </div>
      </div>
      
      <!-- 预览模式：显示预览内容 -->
      <div v-else-if="previewData && previewData.success" class="preview-container">
        <!-- 页面信息 -->
        <div class="preview-section">
          <div class="section-title">
            <el-icon><Document /></el-icon>
            <span>页面信息</span>
          </div>
          <div class="info-grid">
            <div class="info-item">
              <span class="info-label">标题：</span>
              <span class="info-value">{{ previewData.main_page.title }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">URL：</span>
              <span class="info-value url-text">{{ previewData.main_page.url }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">内容长度：</span>
              <span class="info-value">{{ previewData.main_page.content_length.toLocaleString() }} 字符</span>
            </div>
            <div class="info-item">
              <span class="info-label">发现链接：</span>
              <span class="info-value">{{ previewData.main_page.links_count }} 个</span>
            </div>
            <div class="info-item">
              <span class="info-label">预计爬取：</span>
              <span class="info-value highlight">{{ previewData.estimated_pages }} 个页面</span>
            </div>
          </div>
        </div>

        <!-- 内容预览 -->
        <div class="preview-section">
          <div class="section-title">
            <el-icon><Reading /></el-icon>
            <span>内容预览</span>
          </div>
          <div class="content-preview">
            {{ previewData.main_page.content_preview }}
          </div>
        </div>

        <!-- 链接列表 - 表格形式 -->
        <div class="preview-section" v-if="previewData.discovered_links.length > 0">
          <div class="section-title">
            <el-icon><Link /></el-icon>
            <span>发现的文档链接（共 {{ previewData.discovered_links.length }} 个）</span>
          </div>
          <div class="links-table-wrapper">
            <table class="links-table">
              <thead>
                <tr>
                  <th class="col-index">#</th>
                  <th class="col-title">标题</th>
                  <th class="col-date">发布日期</th>
                  <th class="col-link">文档链接</th>
                </tr>
              </thead>
              <tbody>
                <tr 
                  v-for="(link, index) in previewData.discovered_links" 
                  :key="index"
                  class="link-row"
                >
                  <td class="col-index">{{ index + 1 }}</td>
                  <td class="col-title">
                    <span class="link-title-text" :title="link.title">
                      {{ link.title }}
                    </span>
                  </td>
                  <td class="col-date">
                    <span v-if="link.publish_date" class="date-badge">
                      {{ link.publish_date }}
                    </span>
                    <span v-else class="date-unknown">未知</span>
                  </td>
                  <td class="col-link">
                    <el-link 
                      :href="link.url" 
                      target="_blank" 
                      type="primary"
                      class="link-url"
                      :title="link.url"
                    >
                      <span class="link-url-text">{{ link.url }}</span>
                    </el-link>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- 目标知识库选择 - 放在最下面 -->
        <div class="preview-section knowledge-base-section">
          <div class="section-title">
            <el-icon><Folder /></el-icon>
            <span>目标知识库</span>
          </div>
          <div class="kb-selector">
            <el-select 
              v-model="selectedKnowledgeBaseId" 
              placeholder="选择目标知识库"
              size="large"
              style="width: 100%"
            >
              <el-option
                v-for="kb in knowledgeBases"
                :key="kb.id"
                :label="kb.name"
                :value="kb.id"
              >
                <div class="kb-option">
                  <div class="kb-option-icon" :style="{ backgroundColor: kb.color }">
                    <el-icon><Folder /></el-icon>
                  </div>
                  <div class="kb-option-info">
                    <span class="kb-option-name">{{ kb.name }}</span>
                    <span class="kb-option-desc">{{ kb.description }}</span>
                  </div>
                </div>
              </el-option>
            </el-select>
            <div class="kb-hint">
              <el-icon><InfoFilled /></el-icon>
              <span>爬取的内容将存入所选知识库</span>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showPreview = false" size="large" :disabled="crawling">
            取消
          </el-button>
          <el-button 
            v-if="!crawling"
            @click="handleConfirmCrawl" 
            size="large"
            class="sky-blue-btn"
          >
            <el-icon><VideoCamera /></el-icon>
            <span>开始采集</span>
          </el-button>
          <el-button 
            v-else
            type="danger" 
            @click="handleStopCrawl"
            size="large"
          >
            <el-icon><VideoPause /></el-icon>
            <span>停止采集</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- MediaCrawler 登录对话框 -->
    <el-dialog
      v-model="loginDialogVisible"
      title="媒体账号管理"
      width="500px"
      append-to-body
    >
      <div class="media-login-container">
        <div class="platform-item" :class="{ active: xhsLoginStatus }">
          <div class="platform-icon" style="background-color: #ff2442; color: white;">
            🔴
          </div>
          <div class="platform-info">
            <div class="platform-name">小红书</div>
            <div class="platform-status">
              <el-tag :type="xhsLoginStatus ? 'success' : 'info'" size="small">
                {{ xhsLoginStatus ? '已登录' : '未登录' }}
              </el-tag>
            </div>
          </div>
          <div class="platform-action">
            <el-button 
              v-if="!xhsLoginStatus" 
              type="primary" 
              size="small" 
              @click="handleMediaLogin('xhs')"
              :loading="mediaLoginLoading"
            >
              扫码登录
            </el-button>
            <el-button v-else type="danger" link size="small">
              退出
            </el-button>
          </div>
        </div>
        
        <div class="login-tips" v-if="mediaLoginLoading">
          <el-alert
            title="请注意浏览器弹窗"
            type="info"
            description="已启动浏览器，请在弹出的窗口中用手机小红书App扫码登录。登录成功后窗口会自动关闭。"
            show-icon
            :closable="false"
          />
        </div>
      </div>
    </el-dialog>

    <!-- 关键词搜索对话框 -->
    <el-dialog 
      v-model="showKeywordDialog" 
      :title="keywordSearching ? '正在搜索...' : '搜索结果'"
      width="900px"
      :close-on-click-modal="false"
      class="keyword-result-dialog"
    >
      <!-- 搜索中状态 -->
      <div v-if="keywordSearching" class="simple-loading-content">
        <el-icon class="loading-spinner rotating"><Loading /></el-icon>
        <span class="loading-text">正在搜索中...</span>
      </div>
      
      <!-- 搜索结果 -->
      <div v-else-if="keywordSearchResult" class="keyword-dialog-content">
        <div class="result-header-inline">
          <el-tag type="warning" size="default">
            {{ keywordSearchResult.provider === 'searxng' ? 'SearXNG' : (keywordSearchResult.provider === 'tavily' ? 'Tavily' : (keywordSearchResult.provider === 'none' ? '无' : keywordSearchResult.provider)) }}
          </el-tag>
          <el-tag type="info" size="default">
            共 {{ keywordSearchResult.total }} 条结果
          </el-tag>
          <span class="result-query-text">
            <el-icon><Search /></el-icon>
            {{ keywordSearchResult.query }}
          </span>
        </div>

        <!-- 目标知识库选择 -->
        <div class="kb-selector-bar" v-if="keywordSearchResult.results.length > 0">
          <div class="kb-selector-label">
            <el-icon><Folder /></el-icon>
            <span>目标知识库：</span>
          </div>
          <el-select 
            v-model="selectedKnowledgeBaseId" 
            placeholder="选择目标知识库"
            size="default"
            style="width: 200px"
          >
            <el-option
              v-for="kb in knowledgeBases"
              :key="kb.id"
              :label="kb.name"
              :value="kb.id"
            >
              <div class="kb-option">
                <div class="kb-option-icon" :style="{ backgroundColor: kb.color }">
                  <el-icon><Folder /></el-icon>
                </div>
                <span class="kb-option-name">{{ kb.name }}</span>
              </div>
            </el-option>
          </el-select>
        </div>

        <!-- 批量操作栏 -->
        <div class="batch-actions" v-if="keywordSearchResult.results.length > 0">
          <el-checkbox 
            v-model="selectAllResults" 
            :indeterminate="isIndeterminate"
            @change="handleSelectAllChange"
          >
            全选
          </el-checkbox>
          <span class="selected-count">已选择 {{ selectedResultUrls.length }} 项</span>
          
          <!-- 批量保存按钮 -->
          <el-button 
            type="primary"
            size="small"
            :loading="batchSaving"
            @click="handleBatchSave"
          >
            <el-icon><FolderAdd /></el-icon>
            <span>全部保存到知识库</span>
          </el-button>
          
          <!-- 批量爬取按钮 -->
          <el-button 
            class="white-blue-btn" 
            size="small"
            :disabled="selectedResultUrls.length === 0"
            @click="handleBatchCrawl"
          >
            <el-icon><VideoCamera /></el-icon>
            <span>爬取选中项</span>
          </el-button>
        </div>

        <!-- 搜索结果列表 -->
        <div class="search-results-list dialog-list">
          <div 
            v-for="(item, index) in keywordSearchResult.results" 
            :key="index"
            class="search-result-item"
            :class="{ 'selected': selectedResultUrls.includes(item.url) }"
          >
            <div class="result-item-checkbox">
              <el-checkbox 
                :model-value="selectedResultUrls.includes(item.url)"
                @change="(val: boolean) => handleResultSelect(item.url, val)"
              />
            </div>
            <div class="result-item-content">
              <div class="result-item-header">
                <span class="result-index">{{ index + 1 }}</span>
                <el-tag size="small" type="info" v-if="item.domain">
                  {{ item.domain }}
                </el-tag>
                <span class="result-score">
                  相关度: {{ (item.score * 100).toFixed(0) }}%
                </span>
              </div>
              <div class="result-item-title">
                <el-link :href="item.url" target="_blank" type="primary">
                  {{ item.title || '无标题' }}
                </el-link>
              </div>
              <div class="result-item-snippet">
                {{ item.snippet }}
              </div>
              <div class="result-item-url">
                <el-icon><Link /></el-icon>
                <span>{{ item.url }}</span>
              </div>
              <div class="result-item-actions">
                <!-- 保存按钮 -->
                <el-button 
                  v-if="!savedResults.has(item.url) && !savingResults.has(item.url)"
                  type="primary"
                  size="small" 
                  @click="handleSaveResult(item)"
                >
                  <el-icon><DocumentAdd /></el-icon>
                  <span>保存到知识库</span>
                </el-button>
                
                <!-- 保存中 -->
                <el-button 
                  v-if="savingResults.has(item.url)"
                  type="primary"
                  size="small" 
                  loading
                  disabled
                >
                  保存中...
                </el-button>
                
                <!-- 已保存 -->
                <el-button 
                  v-if="savedResults.has(item.url)"
                  type="success"
                  size="small" 
                  disabled
                >
                  <el-icon><CircleCheck /></el-icon>
                  <span>已保存</span>
                </el-button>
                
                <!-- 查看文档 -->
                <el-button 
                  v-if="savedResults.has(item.url)"
                  type="primary"
                  size="small"
                  text
                  @click="viewSavedDocument(item.url)"
                >
                  查看文档
                </el-button>
                
                <!-- 爬取按钮 -->
                <el-button 
                  class="white-blue-btn" 
                  size="small" 
                  @click="handleSingleCrawl(item)"
                >
                  <el-icon><VideoCamera /></el-icon>
                  <span>爬取此页</span>
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <!-- 无结果提示 -->
        <div v-if="keywordSearchResult.results.length === 0" class="no-results">
          <el-empty description="未找到相关结果，请尝试其他关键词" />
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showKeywordDialog = false" size="large">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 检索过程可视化 -->
    <div v-if="showSearchProcess" class="search-process-container">
      <SearchProcess
        :steps="searchSteps"
        :progress="searchProgress"
        :loading="keywordSearching || loading"
        :progress-text="searchProgressText"
      />
    </div>

    <!-- 子域名确认对话框 -->
    <el-dialog 
      v-model="showSubdomainConfirmDialog" 
      title="安全扫描设置"
      width="500px"
      :close-on-click-modal="false"
      class="subdomain-confirm-dialog"
    >
      <div class="subdomain-confirm-content">
        <div class="confirm-info">
          <el-icon class="confirm-icon"><Warning /></el-icon>
          <div class="confirm-text">
            <p>即将扫描域名: <strong>{{ pendingSecurityDomain }}</strong></p>
            <p class="confirm-tip">请选择扫描范围</p>
          </div>
        </div>
        
        <div class="subdomain-option">
          <el-checkbox v-model="includeSubdomains" size="large">
            <span class="option-label">包含子域名扫描</span>
          </el-checkbox>
          <div class="option-hint" v-if="includeSubdomains">
            <el-icon><InfoFilled /></el-icon>
            <span>系统将自动发现并扫描子域名 *.{{ pendingSecurityDomain }}</span>
          </div>
          <div class="option-hint" v-else>
            <el-icon><InfoFilled /></el-icon>
            <span>仅扫描当前域名 {{ pendingSecurityDomain }} 及其路径</span>
          </div>
          <div class="option-warning" v-if="includeSubdomains">
            <el-icon><Clock /></el-icon>
            <span>子域名扫描需要更长时间，请耐心等待</span>
          </div>
        </div>
        
        <div class="subdomain-option" style="margin-top: 15px;">
           <el-checkbox v-model="enhancedMode" size="large">
             <span class="option-label">开启增强模式 (抗反爬虫)</span>
           </el-checkbox>
           <div class="option-hint" v-if="enhancedMode">
             <el-icon><Monitor /></el-icon>
             <span>使用浏览器模拟技术，可突破部分网站的反爬限制 (速度较慢)</span>
           </div>
           <div class="option-hint" v-else>
             <el-icon><InfoFilled /></el-icon>
             <span>使用快速扫描模式 (速度快，容易被拦截)</span>
           </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showSubdomainConfirmDialog = false" size="large">
            取消
          </el-button>
          <el-button 
            type="primary" 
            @click="confirmSecurityScan" 
            size="large"
            class="sky-blue-btn"
          >
            <el-icon><Search /></el-icon>
            <span>开始扫描</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 安全扫描对话框 -->
    <el-dialog 
      v-model="showSecurityDialog" 
      :title="securityScanning ? '正在扫描...' : '安全扫描报告'"
      width="900px"
      :close-on-click-modal="false"
      class="security-result-dialog"
    >
        <!-- 扫描进展看板 (当正在扫描或刚完成时显示状态) -->
        <!-- 扫描进展看板 (当正在扫描或刚完成时显示状态) -->
        <SecurityDashboard
          v-if="securityScanning || currentSecurityScanStatus || securityScanResult"
          :result="securityScanResult"
          :scanning="securityScanning"
          :status="currentSecurityScanStatus"
          :accumulated-pages="accumulatedPages"
          :accumulated-issues="accumulatedIssues"
          :accumulated-external-links="accumulatedExternalLinks"
        />
      
      <template #footer>
        <el-button 
            type="danger" 
            plain 
            icon="VideoPause" 
            @click="handleStopSecurityScan" 
            :disabled="!securityScanning" 
            v-if="securityScanning"
            size="large"
            style="margin-right: 12px"
        >
            停止扫描
        </el-button>
        <el-button 
            @click="handleArchiveReport" 
            type="warning"
            plain
            size="large"
            v-if="!securityScanning && securityScanResult"
            :loading="archivingReport"
            style="margin-right: 12px"
        >
            <el-icon><FolderAdd /></el-icon>
            存档
        </el-button>
        <el-button @click="handleCloseSecurityDialog" size="large">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 批量爬取确认对话框 -->
    <el-dialog 
      v-model="showBatchCrawlDialog" 
      title="确认爬取" 
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="batch-crawl-confirm">
        <div class="confirm-info">
          <el-icon class="confirm-icon"><InfoFilled /></el-icon>
          <div class="confirm-text">
            <p>您选择了 <strong>{{ selectedResultUrls.length }}</strong> 个页面进行爬取</p>
            <p class="confirm-tip">爬取的内容将存入知识库，供后续检索使用</p>
          </div>
        </div>
        
        <div class="selected-urls-list">
          <div class="list-header">待爬取URL列表：</div>
          <div class="url-list">
            <div 
              v-for="(url, index) in selectedResultUrls" 
              :key="index"
              class="url-item"
            >
              <span class="url-index">{{ index + 1 }}.</span>
              <span class="url-text">{{ url }}</span>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showBatchCrawlDialog = false" size="large">
            取消
          </el-button>
          <el-button 
            type="primary" 
            @click="confirmBatchCrawl" 
            size="large"
            :loading="batchCrawling"
          >
            <el-icon><VideoCamera /></el-icon>
            <span>开始爬取</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 批量爬取进度对话框 -->
    <el-dialog 
      v-model="showBatchCrawlProgress" 
      title="正在爬取" 
      width="600px"
      :close-on-click-modal="false"
      :show-close="false"
    >
      <div class="batch-crawl-progress">
        <div class="progress-header">
          <el-icon class="crawling-icon rotating"><Loading /></el-icon>
          <h3>正在爬取中...</h3>
        </div>
        
        <div class="progress-stats">
          <div class="stat-item">
            <div class="stat-value">{{ batchCrawlProgress.current }} / {{ batchCrawlProgress.total }}</div>
            <div class="stat-label">爬取进度</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ batchCrawlProgress.success }}</div>
            <div class="stat-label">成功</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ batchCrawlProgress.failed }}</div>
            <div class="stat-label">失败</div>
          </div>
        </div>

        <el-progress 
          :percentage="batchCrawlProgressPercent" 
          :stroke-width="12"
          :color="'#4285f4'"
        />

        <div v-if="batchCrawlProgress.currentUrl" class="current-crawling">
          <div class="current-label">当前正在爬取：</div>
          <div class="current-url">{{ batchCrawlProgress.currentUrl }}</div>
        </div>
      </div>

      <template #footer>
        <div class="dialog-footer">
          <el-button 
            type="danger" 
            @click="stopBatchCrawl" 
            size="large"
          >
            <el-icon><VideoPause /></el-icon>
            <span>停止爬取</span>
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 检索结果区域 -->
    <div v-if="result" class="result-container">
      <div class="result-header">
        <div class="result-title">
          <el-icon class="result-icon"><DocumentChecked /></el-icon>
          <span>检索结果</span>
        </div>
        <div class="result-meta">
          <el-tag :type="getMethodTagType(result.retrieval_method)" size="large">
            {{ getMethodLabel(result.retrieval_method) }}
          </el-tag>
          <el-tag type="info" size="large">
            置信度: {{ (result.confidence * 100).toFixed(0) }}%
          </el-tag>
        </div>
      </div>

      <div class="result-query">
        <el-icon><Search /></el-icon>
        <span>{{ result.query }}</span>
      </div>

      <div class="answer-section">
        <div class="section-header">
          <el-icon><Document /></el-icon>
          <span>答案</span>
        </div>
        <div class="answer-text" v-html="formatAnswer(result.content)"></div>
      </div>

      <div class="sources-section" v-if="result.sources.length > 0">
        <div class="section-header">
          <el-icon><Link /></el-icon>
          <span>信息来源 ({{ result.sources.length }})</span>
        </div>
        
        <div class="sources-grid">
          <div 
            v-for="(source, index) in result.sources" 
            :key="index"
            class="source-card"
          >
            <div class="source-header">
              <el-tag size="small" :type="getSourceTagType(source.type)">
                {{ getSourceTypeLabel(source.type) }}
              </el-tag>
              <div class="source-relevance">
                <span>{{ (source.relevance * 100).toFixed(0) }}%</span>
              </div>
            </div>
            <div class="source-title">{{ source.title }}</div>
            <div class="source-snippet">{{ source.snippet }}</div>
            <el-link :href="source.url" target="_blank" type="primary" class="source-link">
              <el-icon><Link /></el-icon>
              <span>查看原文</span>
            </el-link>
          </div>
        </div>
      </div>

      <div class="result-footer">
        <el-icon><Clock /></el-icon>
        <span>{{ result.timestamp }}</span>
      </div>

      <!-- URL爬取提示 -->
      <div v-if="showCrawlSuggestion" class="crawl-suggestion">
        <div class="suggestion-content">
          <el-icon class="suggestion-icon"><InfoFilled /></el-icon>
          <div class="suggestion-text">
            <div class="suggestion-title">检索结果较少？</div>
            <div class="suggestion-desc">您可以爬取该URL以获取更多内容并存入知识库</div>
          </div>
        </div>
        <div class="suggestion-actions">
          <el-button type="primary" @click="handleCrawlUrl" :loading="crawling">
            <el-icon><Link /></el-icon>
            <span>立即爬取</span>
          </el-button>
          <el-button @click="showCrawlSuggestion = false">
            <span>暂不爬取</span>
          </el-button>
        </div>
      </div>
    </div>

    <!-- 检索历史 -->
    <div v-if="history.length > 0" class="history-container">
      <div class="history-header">
        <div class="history-title">
          <el-icon><Clock /></el-icon>
          <span>检索历史</span>
        </div>
        <el-button size="small" text @click="clearHistory">
          <el-icon><Delete /></el-icon>
          清空历史
        </el-button>
      </div>
      
      <div class="history-list">
        <div
          v-for="(item, index) in history"
          :key="index"
          class="history-item"
          @click="loadHistoryItem(item)"
        >
          <div class="history-item-content">
            <div class="history-query">{{ item.query }}</div>
            <div class="history-tags">
              <el-tag size="small" :type="getMethodTagType(item.retrieval_method)">
                {{ getMethodLabel(item.retrieval_method) }}
              </el-tag>
              <el-tag size="small" type="info" v-if="item.sourceType">
                {{ getSourceFilterLabel(item.sourceType) }}
              </el-tag>
            </div>
          </div>
          <div class="history-time">{{ formatTime(item.timestamp) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Position, 
  CircleCheck, 
  Right, 
  Loading, 
  User,
  VideoPause,
  Compass,
  Plus,
  Edit,
  Link,
  Setting,
  Microphone,
  InfoFilled,
  VideoCamera,
  Reading,
  Document,
  Search,
  Clock,
  Delete,
  DocumentChecked,
  Folder,
  Warning,
  SuccessFilled,
  CircleCloseFilled,
  Monitor,
  DataLine,
  List,
  FolderAdd,
  DocumentAdd,
  Film,
  RefreshRight
} from '@element-plus/icons-vue'
import axios from 'axios'
import { answerQuery, crawlUrl, previewUrl, stopCrawl, getCrawlStatus, getSearchSettings, keywordSearch, securityScan, getSecurityScanStatus, stopSecurityScan, saveSearchResult, batchSaveSearchResults, checkUrlsExist, QueryResponse, CrawlUrlResponse, CrawlPreviewResponse, CrawlStatusResponse, SearchSettings, KeywordSearchResponse, KeywordSearchResultItem, SecurityScanResponse, SecurityScanResultData, SecurityScanStatusResponse, SecurityIssueItem, ExternalLinkItem } from '@/api/query'
import SearchProcess from '@/components/SearchProcess.vue'
import SecurityDashboard from '@/components/SecurityDashboard.vue'

// 路由
const router = useRouter()

// 知识库接口
interface KnowledgeBase {
  id: string
  name: string
  description: string
  color: string
  documentCount: number
}

// 知识库列表（目前使用本地数据，后续可改为API获取）
const knowledgeBases = ref<KnowledgeBase[]>([
  { id: 'default', name: '默认知识库', description: '系统默认知识库', color: '#4285f4', documentCount: 0 }
])
const selectedKnowledgeBaseId = ref<string>('default')

// 检索方式选择
const selectedSearchMode = ref<string>('keyword')

// 快捷操作按钮选中状态
const selectedQuickAction = ref<string>('')

const form = ref({
  query: '',
  user_id: '',
  sourceType: 'all' as 'all' | 'crawler' | 'web_search'
})

// 安全扫描相关
const enhancedMode = ref(false)

const loading = ref(false)
const crawling = ref(false)
const currentCrawlTaskId = ref<string | null>(null)  // 当前爬虫任务ID
const result = ref<QueryResponse | null>(null)
const history = ref<QueryResponse[]>([])
const showCrawlSuggestion = ref(false)
const lastQueryUrl = ref('')

// 预览相关状态
const showPreview = ref(false)
const previewData = ref<CrawlPreviewResponse | null>(null)
const isPreviewing = ref(false)

// 搜索设置状态
const searchSettings = ref<SearchSettings | null>(null)

// 关键词搜索结果状态
const keywordSearchResult = ref<KeywordSearchResponse | null>(null)
const showKeywordDialog = ref(false)
const keywordSearching = ref(false)

// 搜索结果保存状态
interface SearchResultWithSaveState extends KeywordSearchResultItem {
  saved?: boolean
  saving?: boolean
  documentId?: number
}
const savingResults = ref<Set<string>>(new Set())  // 正在保存的URL集合
const savedResults = ref<Map<string, number>>(new Map())  // 已保存的URL到文档ID的映射
const batchSaving = ref(false)

// 媒体账号登录相关
const loginDialogVisible = ref(false)
const xhsLoginStatus = ref(false)
const mediaLoginLoading = ref(false)

// 检查登录状态
const checkMediaLoginStatus = async () => {
  try {
    const res = await axios.get('/api/media-crawler/login-status/xhs')
    xhsLoginStatus.value = res.data.logged_in
  } catch (error) {
    console.error('检查登录状态失败', error)
  }
}

// 启动登录
const handleMediaLogin = async (platform: string) => {
  mediaLoginLoading.value = true
  try {
    const res = await axios.post('/api/media-crawler/login', { platform })
    if (res.data.success) {
      ElMessage.success('登录成功！')
      xhsLoginStatus.value = true
    } else {
      ElMessage.warning(res.data.message || '登录未完成')
    }
  } catch (error: any) {
    ElMessage.error('启动登录失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    mediaLoginLoading.value = false
    checkMediaLoginStatus() // 再次检查
  }
}

// 监听 Dialog 打开
watch(loginDialogVisible, (val: boolean) => {
  if (val) {
    checkMediaLoginStatus()
  }
})

// 安全扫描相关状态
// 安全扫描相关状态
const securityScanResult = ref<SecurityScanResultData | null>(null)
const securityScanning = ref(false)
const showSecurityDialog = ref(false)
const showSubdomainConfirmDialog = ref(false)
const includeSubdomains = ref(false)
const pendingSecurityDomain = ref('')
const showAllExternalLinks = ref(false)
const currentSecurityScanStatus = ref<SecurityScanStatusResponse | null>(null)
const securityScanTaskId = ref<string | null>(null)
const scanPollIntervalId = ref<number | null>(null)
// 累计发现的问题和外链（用于实时显示不消失）
const accumulatedIssues = ref<SecurityIssueItem[]>([])
const accumulatedExternalLinks = ref<ExternalLinkItem[]>([])
// 累计扫描过的页面（用于展示）
const accumulatedPages = ref<string[]>([])


// 批量爬取相关状态
const selectedResultUrls = ref<string[]>([])
const selectAllResults = ref(false)
const showBatchCrawlDialog = ref(false)
const showBatchCrawlProgress = ref(false)
const batchCrawling = ref(false)
const batchCrawlStopped = ref(false)
const batchCrawlProgress = ref({
  total: 0,
  current: 0,
  success: 0,
  failed: 0,
  currentUrl: ''
})

// 计算属性：是否部分选中
const isIndeterminate = computed(() => {
  if (!keywordSearchResult.value) return false
  const total = keywordSearchResult.value.results.length
  const selected = selectedResultUrls.value.length
  return selected > 0 && selected < total
})

// 计算属性：批量爬取进度百分比
const batchCrawlProgressPercent = computed(() => {
  if (batchCrawlProgress.value.total === 0) return 0
  return Math.round((batchCrawlProgress.value.current / batchCrawlProgress.value.total) * 100)
})

// 检索过程可视化状态
const showSearchProcess = ref(false)
const searchSteps = ref<Array<{
  title: string
  description?: string
  details?: string[]
  status: 'pending' | 'active' | 'completed'
  duration?: number
}>>([])
const searchProgress = ref(0)
const searchProgressText = ref('')

// 进度条颜色
const progressColor = computed(() => {
  if (searchProgress.value < 30) return '#4285f4'
  if (searchProgress.value < 70) return '#34a853'
  return '#fbbc04'
})

// 检测输入是否为URL
const isUrl = computed(() => {
  const query = form.value.query.trim()
  // 更宽松的URL检测：包含http/https或者包含域名格式
  return /^https?:\/\/.+/.test(query) || 
         /^www\..+\..+/.test(query) ||
         /^[a-zA-Z0-9-]+\.[a-zA-Z]{2,}/.test(query)
})

// 输入类型提示
// 输入类型提示
const inputTypeHint = computed(() => {
  // 如果有明确的选中操作，优先显示相关提示
  if (selectedQuickAction.value === '关键词检索') {
    return '请输入关键词进行全网检索'
  }
  if (selectedQuickAction.value === 'URL爬取') {
    return '请输入要爬取的完整URL (http/https)'
  }

  const query = form.value.query.trim()
  if (!query) {
    if (form.value.sourceType === 'crawler') return '请输入要爬取的URL'
    if (form.value.sourceType === 'web_search') return '请输入关键词'
    return ''
  }
  
  // 优先检测安全扫描模式
  if (query.toLowerCase().startsWith('site:')) {
    return '安全信息检索模式'
  }
  if (query.toLowerCase().startsWith('media:')) {
    return '媒体检索模式 - 请输入URL或关键词'
  }
  return isUrl.value ? '检测到URL，将进行网页爬取' : '关键词检索'
})

const getMethodLabel = (method: string) => {
  const labels: Record<string, string> = {
    knowledge_base: '知识库检索',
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

const getSourceTypeLabel = (type: string) => {
  const labels: Record<string, string> = {
    document: '文档',
    web: '网页',
    crawler: '爬虫采集',
    web_search: '全网搜索',
    live_operation: '实时操作'
  }
  return labels[type] || type
}

const getSourceTagType = (type: string) => {
  const types: Record<string, any> = {
    crawler: 'success',
    web_search: 'warning',
    document: 'info',
    web: 'primary'
  }
  return types[type] || ''
}

const getSourceFilterLabel = (sourceType: string) => {
  const labels: Record<string, string> = {
    all: '全部',
    crawler: '爬虫检索',
    web_search: '全网检索'
  }
  return labels[sourceType] || sourceType
}

const getSourceTypeTagType = (sourceType: string) => {
  const types: Record<string, any> = {
    all: 'info',
    crawler: 'success',
    web_search: 'warning'
  }
  return types[sourceType] || 'info'
}



// 检索方式切换处理 - 纯同步操作
const handleSearchModeChange = (mode: string) => {
  if (mode === 'keyword') {
    form.value.query = ''
    form.value.sourceType = 'web_search'
  } else if (mode === 'url') {
    form.value.query = 'https://'
    form.value.sourceType = 'crawler'
  }
}

const handleAddCommand = async (command: string) => {
  if (command === 'keyword') {
    form.value.query = ''
    form.value.sourceType = 'web_search' // 关键词检索默认全网检索
    
    // 获取搜索设置并显示
    try {
      const settings = await getSearchSettings()
      searchSettings.value = settings
      
      const providerName = settings.provider === 'searxng' ? 'SearXNG' : 'Tavily'
      const statusText = settings.enabled ? '已启用' : '未启用'
      
      ElMessage.success({
        message: `已切换到关键词检索模式（全网检索）\n搜索引擎: ${providerName} | 状态: ${statusText} | 最大结果: ${settings.max_results}`,
        duration: 3000
      })
    } catch (error) {
      console.error('获取搜索设置失败:', error)
      ElMessage.success('已切换到关键词检索模式（全网检索）')
    }
  } else if (command === 'url') {
    form.value.query = 'https://'
    form.value.sourceType = 'crawler' // URL检索默认爬虫检索
    ElMessage.success('已切换到URL爬取模式（爬虫检索）')
  }
}

const formatAnswer = (content: string) => {
  return content.replace(/\n/g, '<br>')
}

const formatTime = (timestamp: string) => {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return date.toLocaleString('zh-CN')
}

const loadHistoryItem = (item: QueryResponse) => {
  result.value = item
  // 滚动到结果区域
  setTimeout(() => {
    document.querySelector('.result-container')?.scrollIntoView({ behavior: 'smooth' })
  }, 100)
}

const setQuickQuery = async (type: string) => {
  // 设置选中状态
  selectedQuickAction.value = type
  
  if (type === '关键词检索') {
    form.value.query = ''
    form.value.sourceType = 'web_search'  // 关键词检索使用全网检索模式
    
    // 获取搜索设置并显示
    try {
      const settings = await getSearchSettings()
      searchSettings.value = settings
      
      const providerName = settings.provider === 'searxng' ? 'SearXNG' : 'Tavily'
      ElMessage.success(`已切换到关键词检索模式，搜索引擎: ${providerName}`)
    } catch (error) {
      console.error('获取搜索设置失败:', error)
      ElMessage.success('已切换到关键词检索模式')
    }
  } else if (type === 'URL爬取') {
    form.value.query = 'https://'
    form.value.sourceType = 'crawler'
  } else if (type === '安全信息检索') {
    form.value.query = 'site:'
    form.value.sourceType = 'crawler'
    ElMessage.success('已切换到安全信息检索模式')
  } else if (type === '媒体检索') {
    form.value.query = 'media:'
    form.value.sourceType = 'crawler'
    ElMessage.success('已切换到媒体检索模式')
  } else if (type === '创建爬虫任务') {
    // 跳转到爬虫管理页面
    ElMessage.info('即将跳转到爬虫管理页面')
  } else if (type === '查看知识库') {
    // 跳转到知识库页面
    ElMessage.info('即将跳转到知识库页面')
  } else if (type === '查看历史') {
    // 滚动到历史记录区域
    ElMessage.info('查看历史记录')
  }
}

// 预览URL
const handlePreview = async () => {
  if (!form.value.query.trim()) {
    ElMessage.warning('请输入URL')
    return
  }

  isPreviewing.value = true

  try {
    console.log('开始预览URL:', form.value.query)
    const response = await previewUrl({
      url: form.value.query,
      max_depth: 3
    })

    console.log('预览成功:', response)

    if (response.success) {
      previewData.value = response
      showPreview.value = true
      ElMessage.success('预览成功')
    } else {
      ElMessage.error(response.error || '预览失败')
    }
  } catch (error: any) {
    console.error('预览失败:', error)
    ElMessage.error('预览失败: ' + (error.message || '请重试'))
  } finally {
    isPreviewing.value = false
  }
}

const handleNormalQuery = async () => {
  loading.value = true
  showCrawlSuggestion.value = false
  
  // 初始化检索过程
  showSearchProcess.value = true
  searchProgress.value = 0
  searchProgressText.value = '准备开始检索...'
  
  // 定义检索步骤
  searchSteps.value = [
    {
      title: '1. 查询分析',
      description: '正在分析您的查询内容...',
      status: 'pending'
    },
    {
      title: '2. 知识库检索',
      description: '正在搜索本地知识库...',
      status: 'pending'
    },
    {
      title: '3. 网络搜索',
      description: '正在进行全网检索...',
      status: 'pending'
    },
    {
      title: '4. 结果整合',
      description: '正在整合检索结果...',
      status: 'pending'
    },
    {
      title: '5. 生成答案',
      description: '正在生成最终答案...',
      status: 'pending'
    }
  ]
  
  try {
    // 步骤1: 查询分析
    searchSteps.value[0].status = 'active'
    searchProgress.value = 10
    searchProgressText.value = '正在分析查询内容...'
    await new Promise(resolve => setTimeout(resolve, 300))
    
    const startTime1 = Date.now()
    searchSteps.value[0].details = [
      `查询内容: ${form.value.query}`,
      `检索模式: ${getSourceFilterLabel(form.value.sourceType)}`,
      '提取关键词中...'
    ]
    await new Promise(resolve => setTimeout(resolve, 400))
    searchSteps.value[0].status = 'completed'
    searchSteps.value[0].duration = Date.now() - startTime1
    
    // 步骤2: 知识库检索
    searchSteps.value[1].status = 'active'
    searchProgress.value = 30
    searchProgressText.value = '正在搜索本地知识库...'
    await new Promise(resolve => setTimeout(resolve, 300))
    
    const startTime2 = Date.now()
    searchSteps.value[1].details = [
      '连接向量数据库...',
      '执行相似度搜索...',
      '检索相关文档...'
    ]
    
    console.log('开始检索，参数:', {
      query: form.value.query,
      sourceType: form.value.sourceType
    })
    
    const queryParams: any = {
      query: form.value.query,
      user_id: form.value.user_id || undefined
    }
    
    // 添加信息源类型筛选
    if (form.value.sourceType !== 'all') {
      queryParams.source_types = [form.value.sourceType]
    }
    
    await new Promise(resolve => setTimeout(resolve, 500))
    searchSteps.value[1].status = 'completed'
    searchSteps.value[1].duration = Date.now() - startTime2
    
    // 步骤3: 网络搜索
    searchSteps.value[2].status = 'active'
    searchProgress.value = 50
    searchProgressText.value = '正在进行全网检索...'
    await new Promise(resolve => setTimeout(resolve, 300))
    
    const startTime3 = Date.now()
    searchSteps.value[2].details = [
      '调用搜索引擎API...',
      '获取网络资源...',
      '过滤相关内容...'
    ]
    
    console.log('发送请求:', queryParams)
    const res = await answerQuery(queryParams)
    console.log('检索成功，结果:', res)
    
    await new Promise(resolve => setTimeout(resolve, 400))
    searchSteps.value[2].status = 'completed'
    searchSteps.value[2].duration = Date.now() - startTime3
    searchSteps.value[2].details?.push(`找到 ${res.sources.length} 个相关来源`)
    
    // 步骤4: 结果整合
    searchSteps.value[3].status = 'active'
    searchProgress.value = 75
    searchProgressText.value = '正在整合检索结果...'
    await new Promise(resolve => setTimeout(resolve, 300))
    
    const startTime4 = Date.now()
    searchSteps.value[3].details = [
      '合并多源数据...',
      '计算相关度分数...',
      '排序结果...'
    ]
    await new Promise(resolve => setTimeout(resolve, 500))
    searchSteps.value[3].status = 'completed'
    searchSteps.value[3].duration = Date.now() - startTime4
    
    // 步骤5: 生成答案
    searchSteps.value[4].status = 'active'
    searchProgress.value = 90
    searchProgressText.value = '正在生成最终答案...'
    await new Promise(resolve => setTimeout(resolve, 300))
    
    const startTime5 = Date.now()
    searchSteps.value[4].details = [
      '分析内容结构...',
      '生成摘要...',
      '格式化输出...'
    ]
    await new Promise(resolve => setTimeout(resolve, 400))
    searchSteps.value[4].status = 'completed'
    searchSteps.value[4].duration = Date.now() - startTime5
    
    // 完成
    searchProgress.value = 100
    searchProgressText.value = '检索完成！'
    
    result.value = { ...res, sourceType: form.value.sourceType }
    history.value.unshift({ ...res, sourceType: form.value.sourceType })
    if (history.value.length > 10) {
      history.value = history.value.slice(0, 10)
    }
    
    // 如果是URL检索且结果较少，显示爬取建议
    if (isUrl.value && res.sources.length < 3) {
      console.log('结果较少，显示爬取建议')
      showCrawlSuggestion.value = true
      lastQueryUrl.value = form.value.query
    }
    
    ElMessage.success('检索成功')
    
    // 延迟隐藏检索过程
    setTimeout(() => {
      showSearchProcess.value = false
    }, 2000)
    
  } catch (error: any) {
    console.error('检索失败:', error)
    
    // 标记当前步骤失败
    const activeStep = searchSteps.value.find(s => s.status === 'active')
    if (activeStep) {
      activeStep.status = 'completed'
      activeStep.details = ['检索失败: ' + (error.message || '未知错误')]
    }
    
    searchProgressText.value = '检索失败'
    ElMessage.error('检索失败: ' + (error.message || '请重试'))
    
    // 如果是URL检索且检索失败，也显示爬取建议
    if (isUrl.value) {
      console.log('检索失败，显示爬取建议')
      showCrawlSuggestion.value = true
      lastQueryUrl.value = form.value.query
    }
    
    // 延迟隐藏检索过程
    setTimeout(() => {
      showSearchProcess.value = false
    }, 3000)
  } finally {
    loading.value = false
  }
}

// 轮询间隔ID
let pollIntervalId: number | null = null

// 爬取进度状态
const crawlProgress = ref({
  pages_crawled: 0,
  documents_created: 0,
  documents_updated: 0,
  documents_skipped: 0,
  current_url: ''
})

// 截断URL显示
const truncateUrl = (url: string, maxLength: number = 60) => {
  if (!url) return ''
  if (url.length <= maxLength) return url
  return url.substring(0, maxLength) + '...'
}

const handleCrawlUrl = async () => {
  // 前置检查 MediaCrawler 登录
  if (form.value.query.trim().toLowerCase().startsWith('media:')) {
    try {
      // 检查登录状态
      await checkMediaLoginStatus()
      if (!xhsLoginStatus.value) {
        ElMessage.warning('检测到媒体搜索，请先登录媒体账号')
        crawling.value = false
        showPreview.value = false // 关闭预览窗口以便显示登录窗口
        loginDialogVisible.value = true
        return
      }
    } catch (e) {
      console.error(e)
    }
  }

  crawling.value = true
  showCrawlSuggestion.value = false
  currentCrawlTaskId.value = null
  crawlProgress.value = { pages_crawled: 0, documents_created: 0, documents_updated: 0, documents_skipped: 0, current_url: '' }
  
  try {
    ElMessage.success('开始爬取网页，请稍候...')
    
    // 使用当前输入的URL
    const urlToCrawl = form.value.query
    
    const crawlParams = {
      url: urlToCrawl,
      max_depth: 3,
      max_pages: 0,
      auto_search: false,
      search_query: undefined
    }
    
    console.log('开始爬取URL:', crawlParams)
    const res: CrawlUrlResponse = await crawlUrl(crawlParams)
    
    // 保存任务ID用于停止和轮询
    if (res.task_id) {
      currentCrawlTaskId.value = res.task_id
      console.log('爬虫任务已启动，任务ID:', res.task_id)
      
      // 开始轮询任务状态
      startPollingCrawlStatus(res.task_id)
    } else {
      // 如果没有task_id，说明是同步执行完成的
      handleCrawlComplete(res)
    }
    
  } catch (error: any) {
    console.error('爬取失败:', error)
    ElMessage.error('爬取失败: ' + (error.message || '请重试'))
    crawling.value = false
    currentCrawlTaskId.value = null
  }
}

// 开始轮询爬虫状态
const startPollingCrawlStatus = (taskId: string) => {
  // 清除之前的轮询
  if (pollIntervalId) {
    clearInterval(pollIntervalId)
  }
  
  // 每1秒轮询一次
  pollIntervalId = window.setInterval(async () => {
    try {
      const status: CrawlStatusResponse = await getCrawlStatus(taskId)
      console.log('爬虫状态:', status)
      
      // 更新进度
      crawlProgress.value = {
        pages_crawled: status.pages_crawled,
        documents_created: status.documents_created,
        documents_updated: status.documents_updated,
        documents_skipped: status.documents_skipped || 0,
        current_url: status.current_url || ''
      }
      
      // 检查是否完成
      if (status.status === 'completed' || status.status === 'stopped' || status.status === 'failed') {
        // 停止轮询
        if (pollIntervalId) {
          clearInterval(pollIntervalId)
          pollIntervalId = null
        }
        
        // 处理完成
        handleCrawlComplete({
          success: status.status === 'completed',
          message: status.status === 'stopped' ? '爬取已停止' : (status.status === 'completed' ? '爬取完成' : '爬取失败'),
          pages_crawled: status.pages_crawled,
          documents_created: status.documents_created,
          documents_updated: status.documents_updated,
          documents_skipped: status.documents_skipped || 0,
          errors: status.errors,
          task_id: taskId,
          stopped: status.stopped
        })
      }
    } catch (error: any) {
      console.error('获取爬虫状态失败:', error)
      // 如果获取状态失败，停止轮询
      if (pollIntervalId) {
        clearInterval(pollIntervalId)
        pollIntervalId = null
      }
      crawling.value = false
      currentCrawlTaskId.value = null
      ElMessage.error('获取爬虫状态失败')
    }
  }, 1000)
}

// 处理爬取完成
const handleCrawlComplete = async (res: CrawlUrlResponse) => {
  crawling.value = false
  
  if (res.stopped) {
    ElMessage.warning('爬取已被用户停止')
    await ElMessageBox.alert(
      `爬取已停止。\n\n` +
      `- 已爬取页面: ${res.pages_crawled} 个\n` +
      `- 新建文档: ${res.documents_created} 个\n` +
      `- 更新文档: ${res.documents_updated} 个\n` +
      `- 跳过文档: ${res.documents_skipped || 0} 个（内容无变化）`,
      '爬取已停止',
      { type: 'warning' }
    )
  } else if (res.success) {
    await ElMessageBox.alert(
      `爬取完成！内容已存入知识库。\n\n` +
      `- 爬取页面: ${res.pages_crawled} 个\n` +
      `- 新建文档: ${res.documents_created} 个\n` +
      `- 更新文档: ${res.documents_updated} 个\n` +
      `- 跳过文档: ${res.documents_skipped || 0} 个（内容无变化）\n` +
      (res.errors.length > 0 ? `\n错误: ${res.errors.length} 个` : ''),
      '爬取成功',
      { type: 'success' }
    )
    
    ElMessage.success('内容已成功存入知识库')
    form.value.query = ''
  } else {
    ElMessage.error('爬取失败: ' + (res.errors[0] || '未知错误'))
  }
  
  currentCrawlTaskId.value = null
  showPreview.value = false
}

const handleStopCrawl = async () => {
  if (!currentCrawlTaskId.value) {
    ElMessage.warning('没有正在进行的爬取任务')
    return
  }
  
  try {
    const response = await stopCrawl(currentCrawlTaskId.value)
    
    if (response.success) {
      ElMessage.success('已发送停止信号')
      // 不立即设置crawling为false，等待轮询确认停止
    } else {
      ElMessage.error('停止爬取失败')
    }
  } catch (error: any) {
    console.error('停止爬取失败:', error)
    ElMessage.error('停止爬取失败: ' + (error.message || '请重试'))
  }
}

// 确认采集
const handleConfirmCrawl = async () => {
  // 不关闭对话框，让用户可以看到爬取进度并支持停止操作
  // 对话框会在爬取完成后由 handleCrawlComplete 关闭
  await handleCrawlUrl()
}

const handleQuery = async () => {
  if (!form.value.query.trim()) {
    ElMessage.warning('请输入检索内容或URL')
    return
  }

  console.log('开始处理查询:', form.value.query)
  console.log('是否为URL:', isUrl.value)
  console.log('当前模式:', form.value.sourceType)

  // 检查是否为安全信息检索模式（site:开头）
  if (form.value.query.trim().toLowerCase().startsWith('site:')) {
    console.log('检测到site:前缀，执行安全扫描')
    await handleSecurityScan()
    return
  }

  // 检查是否为MediaCrawler模式（media:开头）
  if (form.value.query.trim().toLowerCase().startsWith('media:')) {
    console.log('检测到media:前缀，执行MediaCrawler爬取')
    // 直接调用爬取，后端会处理media:前缀
    form.value.sourceType = 'crawler'
    showPreview.value = true  // 打开进度对话框，显示爬取状态
    await handleCrawlUrl()
    return
  }

  // 自动判断输入类型
  if (isUrl.value) {
    // URL输入，自动设置为爬虫检索
    form.value.sourceType = 'crawler'
    console.log('检测到URL，设置为爬虫检索模式')
    
    // 先预览，不直接爬取
    await handlePreview()
  } else {
    // 关键词输入 - 直接调用搜索引擎进行全网检索
    console.log('关键词输入，直接调用搜索引擎')
    form.value.sourceType = 'web_search'  // 自动切换到全网检索模式
    await handleKeywordSearch()
  }
}

// 安全扫描处理函数 - 先显示确认对话框
const handleSecurityScan = async () => {
  // 提取域名
  let domain = form.value.query.trim()
  if (domain.toLowerCase().startsWith('site:')) {
    domain = domain.substring(5).trim()
  }
  
  if (!domain) {
    ElMessage.warning('请输入要扫描的域名，如: site:example.com')
    return
  }
  
  // 保存域名并显示确认对话框
  pendingSecurityDomain.value = domain
  includeSubdomains.value = false  // 默认不包含子域名
  showSubdomainConfirmDialog.value = true
}

// 确认安全扫描 - 执行实际扫描
const confirmSecurityScan = async () => {
  // 关闭确认对话框
  showSubdomainConfirmDialog.value = false
  
  const domain = pendingSecurityDomain.value
  
  // 显示扫描对话框
  showSecurityDialog.value = true
  securityScanning.value = true
  securityScanResult.value = null
  currentSecurityScanStatus.value = null
  accumulatedIssues.value = []
  accumulatedExternalLinks.value = []
  accumulatedPages.value = []
  showAllExternalLinks.value = false  // 重置外链显示状态
  
  try {
    console.log('开始安全扫描:', domain, '包含子域名:', includeSubdomains.value)
    
    // 1. 启动任务
    const res = await securityScan({
      domain: domain,
      max_pages: 0, // 0表示无上限
      check_external_links: true,
      check_sensitive_info: true,
      check_illegal_content: true,
      check_errors: true,
      include_subdomains: includeSubdomains.value,
      enhanced_mode: enhancedMode.value
    })
    
    if (res.success && res.task_id) {
       securityScanTaskId.value = res.task_id
       console.log('安全扫描任务启动成功, Task ID:', res.task_id)
       
       // 2. 开始轮询状态
       startPollingSecurityScan(res.task_id)
       
    } else {
      ElMessage.error(res.message || '启动扫描失败')
      securityScanning.value = false
    }
    
  } catch (error: any) {
    console.error('安全扫描启动失败:', error)
    // 出错时关闭对话框
    showSecurityDialog.value = false
    ElMessage.error('安全扫描启动失败: ' + (error.message || '请重试'))
    securityScanning.value = false
  }
}

// 轮询安全扫描状态
const startPollingSecurityScan = (taskId: string) => {
  if (scanPollIntervalId.value) clearInterval(scanPollIntervalId.value)
  
  scanPollIntervalId.value = window.setInterval(async () => {
    try {
      const status = await getSecurityScanStatus(taskId)
      currentSecurityScanStatus.value = status
      
      // 累计新发现的问题
      if (status.latest_issues && status.latest_issues.length > 0) {
        status.latest_issues.forEach(issue => {
          //简单去重：根据标题和URL判断
          const exists = accumulatedIssues.value.some(item => item.title === issue.title && item.url === issue.url)
          if (!exists) {
            accumulatedIssues.value.unshift(issue)
          }
        })
      }

      // 累计新发现的外链
      if (status.latest_external_links && status.latest_external_links.length > 0) {
        status.latest_external_links.forEach(link => {
          //简单去重：根据URL判断
          const exists = accumulatedExternalLinks.value.some(item => item.url === link.url)
          if (!exists) {
            accumulatedExternalLinks.value.unshift(link)
          }
        })
      }
      
      // 累计扫描页面 (更频繁地记录，利用current_url的变化)
      // 累计扫描页面 (更频繁地记录，利用current_url的变化)
      if (status.current_url && !accumulatedPages.value.includes(status.current_url)) {
         accumulatedPages.value.unshift(status.current_url)
      }
      
      // 修正页面计数显示逻辑：如果后端提供了pages_scanned，且它大于累计页面的长度，则补充占位显示或至少确保数值正确
      // 注意：模板中统计卡片已经使用了 currentSecurityScanStatus?.pages_scanned || 0
      
      console.log('扫描进度:', status.pages_scanned, status.current_url)
      
      if (status.status === 'completed' || status.status === 'failed' || status.status === 'stopped') {
        if (scanPollIntervalId.value) {
           clearInterval(scanPollIntervalId.value)
           scanPollIntervalId.value = null
        }
        
        securityScanning.value = false
        
        if ((status.status === 'completed' || status.status === 'stopped') && status.result) {
          securityScanResult.value = status.result
          // 确保积累的数据是完整的最终结果
          accumulatedIssues.value = status.result.issues
          accumulatedExternalLinks.value = status.result.external_links
          // accumulatedPages 可能没有完整列表在result中(result只有count)，所以保持原样或清除
          // status.result.pages_scanned 是数字。
          // 如果需要完整页面列表，后端需要返回。目前只返回了count。
          // accumulatedPages 是前端自己累积的。
          const totalIssues = status.result.issues.length
          const externalLinksCount = status.result.external_links?.length || 0
          
          if (status.status === 'stopped') {
             ElMessage.info('扫描已停止')
          }
          
          if (totalIssues > 0) {
            ElMessage.warning(`扫描结束，发现 ${totalIssues} 个安全问题，${externalLinksCount} 个外链`)
          } else {
            ElMessage.success(`扫描结束，发现 ${externalLinksCount} 个外链，未发现明显安全问题`)
          }
        } else {
           ElMessage.error(status.error || '扫描失败')
        }
      }
    } catch (error) {
       console.error('获取扫描状态失败:', error)
       if (scanPollIntervalId.value) {
           clearInterval(scanPollIntervalId.value)
           scanPollIntervalId.value = null
        }
        securityScanning.value = false
        ElMessage.error('获取扫描进度失败')
    }
  }, 1000)
}

// 停止安全扫描
const handleStopSecurityScan = async () => {
    if (!securityScanTaskId.value) return
    try {
        await stopSecurityScan(securityScanTaskId.value)
        ElMessage.warning('正在停止扫描...')
    } catch (e) {
        ElMessage.error('停止扫描失败')
    }
}

// 关闭安全扫描对话框
const handleCloseSecurityDialog = () => {
    if (securityScanning.value) {
        handleStopSecurityScan()
    }
    showSecurityDialog.value = false
}

// --- 存档功能 ---
const archivingReport = ref(false)

const handleArchiveReport = async () => {
  if (!securityScanResult.value) return
  
  archivingReport.value = true
  try {
    // 构造请求数据，如果 currentTaskId 丢失可能需要从 securityScanResult 或 pendingSecurityDomain 推断
    const taskId = securityScanTaskId.value || 'unknown_' + Date.now()
    
    // 如果 securityScanResult.value 没有 domain 字段（可能是旧结构），使用 pendingSecurityDomain
    const domain = securityScanResult.value.target_domain || pendingSecurityDomain.value

    const payload = {
        domain: domain,
        task_id: taskId,
        status: securityScanResult.value.status || 'completed',
        start_time: securityScanResult.value.scan_start,
        end_time: securityScanResult.value.scan_end || new Date().toISOString(),
        pages_scanned: securityScanResult.value.pages_scanned,
        issues_count: securityScanResult.value.issues.length,
        external_links_count: securityScanResult.value.external_links.length,
        issues: securityScanResult.value.issues,
        external_links: securityScanResult.value.external_links,
        issues_summary: issuesSummary.value,
        scanned_pages: (securityScanResult.value.search_results && securityScanResult.value.search_results.length > 0) 
            ? securityScanResult.value.search_results 
            : accumulatedPages.value.map(url => ({ title: '已扫描页面', url: url })) // Fallback to accumulated pages
    }
    
    await axios.post('/api/security/reports', payload)
    ElMessage.success('安全报告已成功存档到【安全管理】')
    
  } catch (error) {
    console.error('Archive failed:', error)
    ElMessage.error('存档失败')
  } finally {
    archivingReport.value = false
  }
}





// 计算属性：问题摘要
const issuesSummary = computed(() => {
    const summary = {
        critical: 0,
        high: 0,
        medium: 0,
        low: 0,
        info: 0
    }
    
    // 如果有完整结果，优先使用完整结果的统计
    if (securityScanResult.value && securityScanResult.value.issues_summary) {
        return securityScanResult.value.issues_summary
    }

    // 否则从累积的问题中动态计算
    accumulatedIssues.value.forEach(issue => {
        if (issue.severity in summary) {
            summary[issue.severity as keyof typeof summary]++
        }
    })
    
    return summary
})

// 关键词搜索处理函数
const handleKeywordSearch = async () => {
  // 显示对话框并开始搜索
  showKeywordDialog.value = true
  keywordSearching.value = true
  keywordSearchResult.value = null
  result.value = null  // 清除之前的结果
  selectedResultUrls.value = []  // 清空选择
  selectAllResults.value = false
  
  try {
    // 调用关键词搜索API
    console.log('调用关键词搜索API:', form.value.query)
    const res = await keywordSearch({ query: form.value.query })
    keywordSearchResult.value = res
    
    // 保持对话框打开，显示结果
    if (res.success) {
      ElMessage.success(`搜索完成，找到 ${res.total} 个结果`)
      // 检查哪些URL已保存
      await checkSavedUrls()
    } else {
      ElMessage.error(res.message || '搜索失败')
    }
    
  } catch (error: any) {
    console.error('关键词搜索失败:', error)
    keywordSearchResult.value = {
      success: false,
      query: form.value.query,
      results: [],
      total: 0,
      provider: 'unknown',
      message: '搜索失败: ' + (error.message || '未知错误')
    }
    ElMessage.error('搜索失败: ' + (error.message || '请重试'))
  } finally {
    keywordSearching.value = false
  }
}

// 处理单个结果选择
const handleResultSelect = (url: string, selected: boolean) => {
  if (selected) {
    if (!selectedResultUrls.value.includes(url)) {
      selectedResultUrls.value.push(url)
    }
  } else {
    const index = selectedResultUrls.value.indexOf(url)
    if (index > -1) {
      selectedResultUrls.value.splice(index, 1)
    }
  }
  // 更新全选状态
  if (keywordSearchResult.value) {
    selectAllResults.value = selectedResultUrls.value.length === keywordSearchResult.value.results.length
  }
}

// 处理全选变化
const handleSelectAllChange = (val: boolean) => {
  if (val && keywordSearchResult.value) {
    selectedResultUrls.value = keywordSearchResult.value.results.map(r => r.url)
  } else {
    selectedResultUrls.value = []
  }
}

// 处理单个URL爬取
const handleSingleCrawl = async (item: KeywordSearchResultItem) => {
  selectedResultUrls.value = [item.url]
  showBatchCrawlDialog.value = true
}

// ============================================================================
// 搜索结果保存相关方法
// ============================================================================

// 检查URL是否已保存
const checkSavedUrls = async () => {
  if (!keywordSearchResult.value || keywordSearchResult.value.results.length === 0) {
    return
  }
  
  try {
    const urls = keywordSearchResult.value.results.map(r => r.url)
    const res = await checkUrlsExist(urls)
    
    // 更新保存状态
    savedResults.value.clear()
    for (const [url, docId] of Object.entries(res.document_ids)) {
      if (docId !== null) {
        savedResults.value.set(url, docId)
      }
    }
  } catch (error) {
    console.error('检查URL失败:', error)
  }
}

// 保存单个搜索结果
const handleSaveResult = async (item: KeywordSearchResultItem) => {
  // 检查是否已保存
  if (savedResults.value.has(item.url)) {
    ElMessage.info('该内容已存在于知识库中')
    return
  }
  
  // 检查是否正在保存
  if (savingResults.value.has(item.url)) {
    return
  }
  
  savingResults.value.add(item.url)
  
  try {
    const res = await saveSearchResult({
      title: item.title,
      url: item.url,
      snippet: item.snippet,
      domain: item.domain
    })
    
    if (res.success) {
      if (res.already_exists) {
        ElMessage.info('该内容已存在于知识库中')
      } else {
        ElMessage.success('保存成功')
      }
      
      // 更新保存状态
      if (res.document_id) {
        savedResults.value.set(item.url, res.document_id)
      }
    }
  } catch (error: any) {
    ElMessage.error('保存失败: ' + (error.message || '请重试'))
  } finally {
    savingResults.value.delete(item.url)
  }
}

// 批量保存所有搜索结果
const handleBatchSave = async () => {
  if (!keywordSearchResult.value || keywordSearchResult.value.results.length === 0) {
    ElMessage.info('没有可保存的结果')
    return
  }
  
  // 过滤出未保存的结果
  const unsavedResults = keywordSearchResult.value.results.filter(
    r => !savedResults.value.has(r.url)
  )
  
  if (unsavedResults.length === 0) {
    ElMessage.info('所有结果已保存')
    return
  }
  
  batchSaving.value = true
  
  try {
    const res = await batchSaveSearchResults(
      unsavedResults.map(r => ({
        title: r.title,
        url: r.url,
        snippet: r.snippet,
        domain: r.domain
      }))
    )
    
    if (res.success) {
      // 更新保存状态
      unsavedResults.forEach((result, index) => {
        const docId = res.document_ids[index]
        if (docId) {
          savedResults.value.set(result.url, docId)
        }
      })
      
      ElMessage.success(
        `保存完成：成功 ${res.saved} 个，跳过 ${res.skipped} 个${res.failed > 0 ? `，失败 ${res.failed} 个` : ''}`
      )
    }
  } catch (error: any) {
    ElMessage.error('批量保存失败: ' + (error.message || '请重试'))
  } finally {
    batchSaving.value = false
  }
}

// 查看已保存的文档
const viewSavedDocument = (url: string) => {
  const docId = savedResults.value.get(url)
  if (docId) {
    // 跳转到知识库管理页面
    router.push({
      path: '/knowledge',
      query: { documentId: docId }
    })
  }
}

// 处理批量爬取按钮点击
const handleBatchCrawl = () => {
  if (selectedResultUrls.value.length === 0) {
    ElMessage.warning('请先选择要爬取的页面')
    return
  }
  showBatchCrawlDialog.value = true
}

// 确认批量爬取
const confirmBatchCrawl = async () => {
  showBatchCrawlDialog.value = false
  showBatchCrawlProgress.value = true
  batchCrawling.value = true
  batchCrawlStopped.value = false
  
  // 初始化进度
  batchCrawlProgress.value = {
    total: selectedResultUrls.value.length,
    current: 0,
    success: 0,
    failed: 0,
    currentUrl: ''
  }
  
  // 逐个爬取URL
  for (const url of selectedResultUrls.value) {
    if (batchCrawlStopped.value) {
      break
    }
    
    batchCrawlProgress.value.currentUrl = url
    
    try {
      console.log('开始爬取URL:', url)
      const res = await crawlUrl({
        url: url,
        max_depth: 1,  // 只爬取当前页面
        max_pages: 1,
        auto_search: false
      })
      
      // 如果返回了task_id，需要等待爬取完成
      if (res.task_id) {
        // 轮询等待完成
        let completed = false
        while (!completed && !batchCrawlStopped.value) {
          await new Promise(resolve => setTimeout(resolve, 1000))
          const status = await getCrawlStatus(res.task_id)
          if (status.status === 'completed' || status.status === 'stopped' || status.status === 'failed') {
            completed = true
            if (status.status === 'completed') {
              batchCrawlProgress.value.success++
            } else {
              batchCrawlProgress.value.failed++
            }
          }
        }
      } else {
        // 同步完成
        if (res.success) {
          batchCrawlProgress.value.success++
        } else {
          batchCrawlProgress.value.failed++
        }
      }
    } catch (error: any) {
      console.error('爬取失败:', url, error)
      batchCrawlProgress.value.failed++
    }
    
    batchCrawlProgress.value.current++
  }
  
  // 爬取完成
  batchCrawling.value = false
  showBatchCrawlProgress.value = false
  
  if (batchCrawlStopped.value) {
    ElMessage.warning(`爬取已停止，成功 ${batchCrawlProgress.value.success} 个，失败 ${batchCrawlProgress.value.failed} 个`)
  } else {
    ElMessage.success(`爬取完成！成功 ${batchCrawlProgress.value.success} 个，失败 ${batchCrawlProgress.value.failed} 个`)
  }
  
  // 清空选择
  selectedResultUrls.value = []
  selectAllResults.value = false
}

// 停止批量爬取
const stopBatchCrawl = () => {
  batchCrawlStopped.value = true
  ElMessage.info('正在停止爬取...')
}

// 重新搜索
const handleRetryKeywordSearch = async () => {
  await handleKeywordSearch()
}

const handleReset = () => {
  form.value = {
    query: '',
    user_id: '',
    sourceType: 'all'
  }
  result.value = null
  showCrawlSuggestion.value = false
  lastQueryUrl.value = ''
  keywordSearchResult.value = null
  securityScanResult.value = null
  // 设置选中状态
  selectedQuickAction.value = '重置搜索'
}

const clearHistory = () => {
  history.value = []
  ElMessage.success('历史记录已清空')
}
</script>

<style scoped lang="scss">
.query-page {
  min-height: 100vh;
  background: #f8f9fa;
  padding: 0;

  // 搜索容器 - Gemini风格
  .search-container {
    max-width: 900px;
    margin: 0 auto;
    padding: 80px 24px 40px;

    .search-header {
      margin-bottom: 32px;

      .header-icon {
        width: 48px;
        height: 48px;
        background: linear-gradient(135deg, #4285f4 0%, #34a853 50%, #fbbc04 75%, #ea4335 100%);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 16px;

        .el-icon {
          font-size: 28px;
          color: white;
        }
      }

      .search-title {
        font-size: 56px;
        font-weight: 400;
        color: #202124;
        margin: 0 0 8px 0;
        letter-spacing: -0.5px;
      }

      .search-subtitle {
        font-size: 32px;
        font-weight: 400;
        color: #5f6368;
        margin: 0;
      }
    }

    // 主搜索框
    .search-box-wrapper {
      background: white;
      border-radius: 28px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
      margin-bottom: 24px;
      transition: box-shadow 0.2s;

      &:hover {
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
      }

      &:focus-within {
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
      }

      .main-search-box {
        display: flex;
        align-items: center;
        padding: 20px 24px;
        gap: 12px;

        .search-input {
          flex: 1;
          border: none;
          outline: none;
          font-size: 18px;
          color: #202124;
          background: transparent;
          line-height: 1.6;

          &::placeholder {
            color: #9aa0a6;
          }
        }

        .search-submit-btn {
          width: 44px;
          height: 44px;
          background: linear-gradient(135deg, #4285f4 0%, #34a853 100%);
          border: none;
          box-shadow: 0 2px 8px rgba(66, 133, 244, 0.3);
          transition: all 0.3s;
          flex-shrink: 0;

          &:hover {
            background: linear-gradient(135deg, #5a95f5 0%, #45b864 100%);
            box-shadow: 0 4px 12px rgba(66, 133, 244, 0.4);
            transform: translateY(-2px);
          }

          &:active {
            transform: translateY(0);
            box-shadow: 0 2px 6px rgba(66, 133, 244, 0.3);
          }

          &.is-loading {
            background: linear-gradient(135deg, #4285f4 0%, #34a853 100%);
          }
        }
      }

      // 工具栏
      .search-toolbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 20px 16px;
        border-top: 1px solid #f1f3f4;

        .toolbar-left,
        .toolbar-right {
          display: flex;
          gap: 8px;
          align-items: center;
        }

        .toolbar-btn {
          color: #5f6368;
          font-size: 14px;
          padding: 6px 12px;
          height: auto;

          &:hover {
            background: #f1f3f4;
            color: #202124;
          }

          .el-icon {
            font-size: 18px;
          }

          span {
            margin-left: 4px;
          }
        }

        .el-tag {
          padding: 4px 12px;
          border-radius: 12px;
          font-size: 13px;
          font-weight: 500;
        }
      }

      .input-hint {
        margin: 0 20px 16px;
        padding: 12px 16px;
        background: #e8f0fe;
        border-radius: 12px;
        color: #1967d2;
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 8px;
      }
    }

    // 快捷操作按钮
    .quick-actions {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 16px;

      &.secondary {
        justify-content: center;
      }

      .action-btn {
        background: white;
        border: 1px solid #dadce0;
        border-radius: 20px;
        padding: 12px 20px;
        height: auto;
        color: #3c4043;
        font-size: 14px;
        transition: all 0.2s;

        &:hover {
          background: #f8f9fa;
          border-color: #dadce0;
          box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }

        &.selected {
          background: #4285f4;
          border-color: #4285f4;
          color: white;
          box-shadow: 0 2px 6px rgba(66, 133, 244, 0.3);

          &:hover {
            background: #3b78e7;
            border-color: #3b78e7;
          }

          .el-icon {
            color: white;
          }
        }

        .el-icon {
          font-size: 18px;
          margin-right: 8px;
        }
      }
    }
  }

  // 检索过程可视化
  .search-process-container {
    max-width: 900px;
    margin: 24px auto;
    padding: 0 24px;
    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
    animation: slideIn 0.3s ease-out;

    .process-header {
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 2px solid #f1f3f4;

      .process-title {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 20px;
        font-weight: 500;
        color: #202124;

        .process-icon {
          font-size: 24px;
          color: #4285f4;

          &.rotating {
            animation: rotate 1s linear infinite;
          }
        }
      }
    }

    .process-steps {
      margin-bottom: 24px;

      .process-step {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        padding: 16px;
        margin-bottom: 12px;
        border-radius: 12px;
        background: #f8f9fa;
        transition: all 0.3s;

        &.active {
          background: #e8f0fe;
          border-left: 4px solid #4285f4;
        }

        &.completed {
          background: #e6f4ea;
          border-left: 4px solid #34a853;
        }

        &.pending {
          opacity: 0.6;
        }

        .step-indicator {
          flex-shrink: 0;
          width: 32px;
          height: 32px;
          display: flex;
          align-items: center;
          justify-content: center;

          .step-icon {
            font-size: 24px;

            &.completed {
              color: #34a853;
            }

            &.active {
              color: #4285f4;

              &.rotating {
                animation: rotate 1s linear infinite;
              }
            }

            &.pending {
              width: 12px;
              height: 12px;
              border-radius: 50%;
              background: #dadce0;
            }
          }
        }

        .step-content {
          flex: 1;

          .step-title {
            font-size: 16px;
            font-weight: 500;
            color: #202124;
            margin-bottom: 6px;
          }

          .step-description {
            font-size: 14px;
            color: #5f6368;
            margin-bottom: 8px;
          }

          .step-details {
            display: flex;
            flex-direction: column;
            gap: 4px;
            margin-top: 8px;

            .detail-item {
              display: flex;
              align-items: center;
              gap: 6px;
              font-size: 13px;
              color: #5f6368;

              .el-icon {
                font-size: 14px;
                color: #9aa0a6;
              }
            }
          }
        }

        .step-duration {
          flex-shrink: 0;
          font-size: 12px;
          color: #9aa0a6;
          padding: 4px 8px;
          background: white;
          border-radius: 6px;
        }
      }
    }

    .process-progress {
      .progress-text {
        text-align: center;
        margin-top: 12px;
        font-size: 14px;
        color: #5f6368;
        font-weight: 500;
      }
    }
  }

  @keyframes slideIn {
    from {
      opacity: 0;
      transform: translateY(-20px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  @keyframes rotate {
    from {
      transform: rotate(0deg);
    }
    to {
      transform: rotate(360deg);
    }
  }

  // 关键词搜索结果容器
  .keyword-results-container {
    max-width: 900px;
    margin: 40px auto;
    padding: 0 24px;

    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid #f1f3f4;

      .result-title {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 22px;
        font-weight: 500;
        color: #202124;

        .result-icon {
          font-size: 24px;
          color: #fbbc04;
        }
      }

      .result-meta {
        display: flex;
        gap: 8px;
      }
    }

    .result-query {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 14px 18px;
      background: #fff8e6;
      border-radius: 12px;
      margin-bottom: 24px;
      font-size: 15px;
      color: #b7791f;
      border: 1px solid #ffeeba;
    }

    // 批量操作栏
    .batch-actions {
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 12px 16px;
      background: #f8f9fa;
      border-radius: 8px;
      margin-bottom: 16px;

      .selected-count {
        font-size: 14px;
        color: #5f6368;
      }

      .el-button {
        margin-left: auto;
      }
    }

    .search-results-list {
      display: flex;
      flex-direction: column;
      gap: 16px;

      .search-result-item {
        display: flex;
        gap: 16px;
        padding: 20px;
        background: #f8f9fa;
        border-radius: 12px;
        border: 1px solid #e8eaed;
        transition: all 0.2s;

        &:hover {
          border-color: #fbbc04;
          box-shadow: 0 2px 8px rgba(251, 188, 4, 0.15);
        }

        &.selected {
          background: #fff8e6;
          border-color: #fbbc04;
        }

        .result-item-checkbox {
          flex-shrink: 0;
          padding-top: 4px;
        }

        .result-item-content {
          flex: 1;
          min-width: 0;
        }

        .result-item-header {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 10px;

          .result-index {
            width: 28px;
            height: 28px;
            background: linear-gradient(135deg, #fbbc04 0%, #f9a825 100%);
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 13px;
            font-weight: 600;
          }

          .result-score {
            margin-left: auto;
            font-size: 13px;
            color: #5f6368;
            font-weight: 500;
          }
        }

        .result-item-title {
          margin-bottom: 10px;

          .el-link {
            font-size: 16px;
            font-weight: 500;
            line-height: 1.4;
          }
        }

        .result-item-snippet {
          font-size: 14px;
          color: #5f6368;
          line-height: 1.6;
          margin-bottom: 12px;
          display: -webkit-box;
          -webkit-line-clamp: 3;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }

        .result-item-url {
          display: flex;
          align-items: center;
          gap: 6px;
          font-size: 12px;
          color: #9aa0a6;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          margin-bottom: 12px;

          .el-icon {
            font-size: 14px;
          }
        }

        .result-item-actions {
          display: flex;
          gap: 8px;
        }
      }
    }

    .no-results {
      padding: 40px 0;
    }
  }

  // 安全扫描结果容器
  .security-results-container {
    max-width: 900px;
    margin: 40px auto;
    padding: 32px;
    background: white;
    border-radius: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid #f1f3f4;

      .result-title {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 22px;
        font-weight: 500;
        color: #202124;

        .result-icon {
          font-size: 24px;
          color: #ea4335;
        }
      }

      .result-meta {
        display: flex;
        gap: 8px;
      }
    }

    .result-query {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 14px 18px;
      background: #fef7e0;
      border-radius: 12px;
      margin-bottom: 24px;
      font-size: 15px;
      color: #5f6368;
      border: 1px solid #feefc3;
    }

    .security-summary {
      margin-bottom: 24px;

      .summary-title {
        font-size: 16px;
        font-weight: 500;
        color: #202124;
        margin-bottom: 16px;
      }

      .summary-cards {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;

        .summary-card {
          padding: 16px 24px;
          border-radius: 12px;
          text-align: center;
          min-width: 80px;

          .card-number {
            font-size: 28px;
            font-weight: 600;
          }

          .card-label {
            font-size: 13px;
            margin-top: 4px;
          }

          &.critical {
            background: #fce8e6;
            color: #c5221f;
          }

          &.high {
            background: #fce8e6;
            color: #ea4335;
          }

          &.medium {
            background: #fef7e0;
            color: #f9ab00;
          }

          &.low {
            background: #e8f0fe;
            color: #4285f4;
          }

          &.info {
            background: #f1f3f4;
            color: #5f6368;
          }

          &.success {
            background: #e6f4ea;
            color: #34a853;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 8px;

            .el-icon {
              font-size: 32px;
            }
          }
        }
      }
    }

    .security-issues {
      margin-bottom: 24px;

      .issues-title {
        font-size: 16px;
        font-weight: 500;
        color: #202124;
        margin-bottom: 16px;
      }

      .issues-list {
        display: flex;
        flex-direction: column;
        gap: 16px;

        .issue-item {
          padding: 20px;
          border-radius: 12px;
          border-left: 4px solid;

          &.critical {
            background: #fce8e6;
            border-left-color: #c5221f;
          }

          &.high {
            background: #fce8e6;
            border-left-color: #ea4335;
          }

          &.medium {
            background: #fef7e0;
            border-left-color: #f9ab00;
          }

          &.low {
            background: #e8f0fe;
            border-left-color: #4285f4;
          }

          &.info {
            background: #f1f3f4;
            border-left-color: #5f6368;
          }

          .issue-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 10px;

            .issue-type {
              font-size: 13px;
              color: #5f6368;
            }
          }

          .issue-title {
            font-size: 16px;
            font-weight: 500;
            color: #202124;
            margin-bottom: 8px;
          }

          .issue-description {
            font-size: 14px;
            color: #5f6368;
            margin-bottom: 12px;
            line-height: 1.5;
          }

          .issue-url {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 13px;
            margin-bottom: 12px;

            .el-icon {
              color: #5f6368;
            }
          }

          .issue-evidence {
            padding: 10px 14px;
            background: rgba(0, 0, 0, 0.05);
            border-radius: 8px;
            margin-bottom: 12px;

            .evidence-label {
              font-size: 12px;
              color: #5f6368;
              margin-right: 8px;
            }

            code {
              font-family: 'Consolas', monospace;
              font-size: 13px;
              color: #c5221f;
            }
          }

          .issue-recommendation {
            display: flex;
            align-items: flex-start;
            gap: 8px;
            padding: 12px;
            background: #e8f0fe;
            border-radius: 8px;
            font-size: 13px;
            color: #1967d2;

            .el-icon {
              flex-shrink: 0;
              margin-top: 2px;
            }
          }
        }
      }
    }

    .external-links-section {
      margin-bottom: 24px;

      .section-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 500;
        color: #202124;
        margin-bottom: 16px;
      }

      .external-links-list {
        display: flex;
        flex-direction: column;
        gap: 12px;

        .external-link-item {
          padding: 14px;
          background: #f8f9fa;
          border-radius: 8px;
          border: 1px solid #e8eaed;

          &.suspicious {
            background: #fef7e0;
            border-color: #f9ab00;
          }

          .link-domain {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 14px;
            font-weight: 500;
            color: #202124;
            margin-bottom: 6px;

            .el-icon {
              color: #f9ab00;
            }
          }

          .link-url {
            font-size: 13px;
            word-break: break-all;
          }

          .link-source {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            color: #5f6368;
            margin-top: 8px;
            
            .el-icon {
              font-size: 14px;
            }
            
            .el-link {
              font-size: 12px;
            }
          }

          .link-reason {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            color: #f9ab00;
            margin-top: 6px;
            
            .el-icon {
              font-size: 14px;
            }
          }
          
          .link-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
            
            .link-index {
              display: inline-flex;
              align-items: center;
              justify-content: center;
              width: 24px;
              height: 24px;
              background: #e8eaed;
              border-radius: 50%;
              font-size: 12px;
              font-weight: 500;
              color: #5f6368;
            }
            
            .suspicious-icon {
              color: #f9ab00;
              font-size: 18px;
            }
            
            .link-domain {
              font-weight: 500;
              color: #202124;
            }
          }
        }
      }

      .more-links {
        text-align: center;
        padding: 12px;
        font-size: 13px;
        color: #5f6368;
      }
    }

    .scan-footer {
      display: flex;
      align-items: center;
      gap: 8px;
      padding-top: 16px;
      border-top: 1px solid #f1f3f4;
      font-size: 13px;
      color: #9aa0a6;
    }
  }

  // 批量爬取确认对话框
  .batch-crawl-confirm {
    .confirm-info {
      display: flex;
      gap: 16px;
      padding: 16px;
      background: #e8f0fe;
      border-radius: 12px;
      margin-bottom: 20px;

      .confirm-icon {
        font-size: 32px;
        color: #4285f4;
        flex-shrink: 0;
      }

      .confirm-text {
        p {
          margin: 0;
          font-size: 15px;
          color: #202124;

          strong {
            color: #4285f4;
            font-size: 18px;
          }
        }

        .confirm-tip {
          margin-top: 8px;
          font-size: 13px;
          color: #5f6368;
        }
      }
    }

    .selected-urls-list {
      .list-header {
        font-size: 14px;
        font-weight: 500;
        color: #202124;
        margin-bottom: 12px;
      }

      .url-list {
        max-height: 200px;
        overflow-y: auto;
        background: #f8f9fa;
        border-radius: 8px;
        padding: 12px;

        .url-item {
          display: flex;
          gap: 8px;
          padding: 8px 0;
          border-bottom: 1px solid #e8eaed;
          font-size: 13px;

          &:last-child {
            border-bottom: none;
          }

          .url-index {
            color: #5f6368;
            flex-shrink: 0;
          }

          .url-text {
            color: #4285f4;
            word-break: break-all;
          }
        }
      }
    }
  }

  // 批量爬取进度对话框
  .batch-crawl-progress {
    .progress-header {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
      margin-bottom: 24px;

      .crawling-icon {
        font-size: 48px;
        color: #4285f4;

        &.rotating {
          animation: rotate 1s linear infinite;
        }
      }

      h3 {
        margin: 0;
        font-size: 18px;
        color: #202124;
      }
    }

    .progress-stats {
      display: flex;
      justify-content: center;
      gap: 32px;
      margin-bottom: 24px;

      .stat-item {
        text-align: center;

        .stat-value {
          font-size: 24px;
          font-weight: 600;
          color: #202124;
        }

        .stat-label {
          font-size: 13px;
          color: #5f6368;
          margin-top: 4px;
        }
      }
    }

    .current-crawling {
      margin-top: 20px;
      padding: 12px;
      background: #f8f9fa;
      border-radius: 8px;

      .current-label {
        font-size: 13px;
        color: #5f6368;
        margin-bottom: 6px;
      }

      .current-url {
        font-size: 14px;
        color: #4285f4;
        word-break: break-all;
      }
    }
  }

  // 结果容器
  .result-container {
    max-width: 900px;
    margin: 40px auto;
    padding: 0 24px;

    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    .result-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid #f1f3f4;

      .result-title {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 22px;
        font-weight: 500;
        color: #202124;

        .result-icon {
          font-size: 24px;
          color: #4285f4;
        }
      }

      .result-meta {
        display: flex;
        gap: 8px;
      }
    }

    .result-query {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 14px 18px;
      background: #f8f9fa;
      border-radius: 12px;
      margin-bottom: 24px;
      font-size: 15px;
      color: #5f6368;
    }

    .section-header {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 18px;
      font-weight: 500;
      color: #202124;
      margin-bottom: 16px;
    }

    .answer-section {
      margin-bottom: 32px;

      .answer-text {
        padding: 24px;
        background: #f8f9fa;
        border-radius: 12px;
        line-height: 1.7;
        color: #3c4043;
        font-size: 15px;
      }
    }

    .sources-section {
      margin-bottom: 24px;

      .sources-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 16px;

        .source-card {
          background: white;
          border: 1px solid #dadce0;
          border-radius: 12px;
          padding: 16px;
          transition: all 0.2s;
          cursor: pointer;

          &:hover {
            border-color: #4285f4;
            box-shadow: 0 2px 8px rgba(66, 133, 244, 0.15);
          }

          .source-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;

            .source-relevance {
              font-size: 13px;
              font-weight: 500;
              color: #4285f4;
            }
          }

          .source-title {
            font-size: 15px;
            font-weight: 500;
            color: #202124;
            margin-bottom: 8px;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
          }

          .source-snippet {
            font-size: 13px;
            color: #5f6368;
            line-height: 1.5;
            margin-bottom: 12px;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            overflow: hidden;
          }

          .source-link {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            font-size: 13px;
            font-weight: 500;
          }
        }
      }
    }

    .result-footer {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #9aa0a6;
      font-size: 13px;
      padding-top: 16px;
      border-top: 1px solid #f1f3f4;
    }

    // 爬取建议
    .crawl-suggestion {
      margin-top: 24px;
      padding: 20px;
      background: linear-gradient(135deg, #e8f4fd 0%, #f0f9ff 100%);
      border: 1px solid #b3d9f2;
      border-radius: 12px;

      .suggestion-content {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        margin-bottom: 16px;

        .suggestion-icon {
          font-size: 24px;
          color: #1890ff;
          flex-shrink: 0;
          margin-top: 2px;
        }

        .suggestion-text {
          flex: 1;

          .suggestion-title {
            font-size: 16px;
            font-weight: 500;
            color: #1890ff;
            margin-bottom: 6px;
          }

          .suggestion-desc {
            font-size: 14px;
            color: #5f6368;
            line-height: 1.5;
          }
        }
      }

      .suggestion-actions {
        display: flex;
        gap: 12px;
        justify-content: flex-end;

        .el-button {
          border-radius: 8px;
          padding: 10px 20px;
          font-size: 14px;
          font-weight: 500;

          .el-icon {
            margin-right: 6px;
          }
        }
      }
    }
  }

  // 历史容器
  .history-container {
    max-width: 900px;
    margin: 24px auto;
    padding: 0 24px;

    background: white;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    .history-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding-bottom: 16px;
      border-bottom: 1px solid #f1f3f4;

      .history-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 18px;
        font-weight: 500;
        color: #202124;
      }
    }

    .history-list {
      display: flex;
      flex-direction: column;
      gap: 8px;

      .history-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 16px;
        background: #f8f9fa;
        border: 1px solid transparent;
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.2s;

        &:hover {
          background: white;
          border-color: #dadce0;
          box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
        }

        .history-item-content {
          flex: 1;

          .history-query {
            font-size: 14px;
            font-weight: 400;
            color: #3c4043;
            margin-bottom: 6px;
          }

          .history-tags {
            display: flex;
            gap: 6px;
          }
        }

        .history-time {
          font-size: 12px;
          color: #9aa0a6;
          white-space: nowrap;
          margin-left: 16px;
        }
      }
    }
  }
}

// 简化的搜索加载对话框样式
.simple-loading-dialog {
  .el-dialog__header {
    display: none;
  }
  
  .el-dialog__body {
    padding: 40px 20px;
  }
}

.simple-loading-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  
  .loading-spinner {
    font-size: 48px;
    color: #1a73e8;
    margin-bottom: 20px;
    
    &.rotating {
      animation: rotate 1s linear infinite;
    }
  }
  
  .loading-text {
    font-size: 16px;
    color: #333;
    font-weight: 500;
  }

  .loading-hint {
    font-size: 13px;
    color: #5f6368;
    margin-top: 12px;
  }
}

// 采集中界面样式
.crawling-container {
  padding: 20px;
  text-align: center;
  
  .crawling-header {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-bottom: 30px;
    
    .crawling-icon {
      font-size: 48px;
      color: #1a73e8;
      margin-bottom: 16px;
      
      &.rotating {
        animation: rotate 1s linear infinite;
      }
    }
    
    h3 {
      font-size: 20px;
      font-weight: 600;
      color: #333;
      margin: 0;
    }
  }
  
  .crawling-stats {
    display: flex;
    justify-content: center;
    gap: 40px;
    margin-bottom: 30px;
    
    .stat-card {
      padding: 20px 30px;
      background: linear-gradient(135deg, #e8f4fd 0%, #f0f7ff 100%);
      border-radius: 12px;
      border: 1px solid #d0e8ff;
      min-width: 120px;
      
      .stat-number {
        font-size: 36px;
        font-weight: 700;
        color: #1a73e8;
        line-height: 1;
        margin-bottom: 8px;
      }
      
      .stat-label {
        font-size: 14px;
        color: #666;
      }
    }
  }
  
  .crawling-current {
    margin-bottom: 20px;
    padding: 16px 20px;
    background: #f5f5f5;
    border-radius: 8px;
    text-align: left;
    
    .current-label {
      font-size: 12px;
      color: #888;
      margin-bottom: 6px;
    }
    
    .current-url {
      font-size: 14px;
      color: #1a73e8;
      word-break: break-all;
      line-height: 1.5;
    }
  }
  
  .crawling-tip {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px 16px;
    background: #fff8e6;
    border-radius: 8px;
    color: #b7791f;
    font-size: 13px;
    
    .el-icon {
      font-size: 16px;
    }
  }
}

// 预览对话框样式
.preview-container {
  .preview-section {
    margin-bottom: 24px;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 12px;

    &:last-child {
      margin-bottom: 0;
    }

    .section-title {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 16px;
      font-weight: 500;
      color: #202124;
      margin-bottom: 16px;

      .el-icon {
        font-size: 20px;
        color: #4285f4;
      }
    }

    .info-grid {
      display: flex;
      flex-direction: column;
      gap: 12px;

      .info-item {
        display: flex;
        align-items: flex-start;
        font-size: 14px;

        .info-label {
          min-width: 90px;
          color: #5f6368;
          font-weight: 500;
        }

        .info-value {
          flex: 1;
          color: #202124;
          word-break: break-all;

          &.url-text {
            color: #1967d2;
          }

          &.highlight {
            color: #ea4335;
            font-weight: 600;
          }
        }
      }
    }

    .content-preview {
      max-height: 150px;
      overflow-y: auto;
      padding: 16px;
      background: white;
      border-radius: 8px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 13px;
      line-height: 1.6;
      color: #3c4043;
      border: 1px solid #dadce0;

      // 灰色滚动条
      &::-webkit-scrollbar {
        width: 6px;
      }
      &::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
      }
      &::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
        &:hover {
          background: #a8a8a8;
        }
      }
    }

    .links-list {
      max-height: 200px;
      overflow-y: auto;
      padding: 12px;
      background: white;
      border-radius: 8px;
      border: 1px solid #dadce0;

      // 灰色滚动条
      &::-webkit-scrollbar {
        width: 6px;
      }
      &::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
      }
      &::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
        &:hover {
          background: #a8a8a8;
        }
      }

      .link-item {
        display: flex;
        align-items: flex-start;
        padding: 8px;
        margin-bottom: 4px;
        border-radius: 6px;
        transition: background 0.2s;

        &:hover {
          background: #f8f9fa;
        }

        .link-index {
          min-width: 30px;
          color: #9aa0a6;
          font-size: 12px;
          font-weight: 500;
        }

        .link-url {
          flex: 1;
          color: #1967d2;
          font-size: 13px;
          word-break: break-all;
        }
      }
    }

    // 链接表格样式
    .links-table-wrapper {
      max-height: 300px;
      overflow-y: auto;
      background: white;
      border-radius: 8px;
      border: 1px solid #dadce0;

      // 灰色滚动条
      &::-webkit-scrollbar {
        width: 6px;
      }
      &::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
      }
      &::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
        &:hover {
          background: #a8a8a8;
        }
      }

      .links-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13px;

        thead {
          position: sticky;
          top: 0;
          background: #f8f9fa;
          z-index: 1;

          th {
            padding: 12px 16px;
            text-align: left;
            font-weight: 600;
            color: #5f6368;
            border-bottom: 2px solid #dadce0;
            white-space: nowrap;

            &.col-index {
              width: 50px;
              text-align: center;
            }

            &.col-title {
              width: 30%;
              min-width: 150px;
            }

            &.col-date {
              width: 120px;
            }

            &.col-link {
              width: 35%;
              min-width: 200px;
            }
          }
        }

        tbody {
          .link-row {
            transition: background 0.2s;

            &:hover {
              background: #f8f9fa;
            }

            td {
              padding: 12px 16px;
              border-bottom: 1px solid #f1f3f4;
              vertical-align: middle;

              &.col-index {
                text-align: center;
                color: #9aa0a6;
                font-weight: 500;
              }

              &.col-title {
                .link-title-text {
                  display: block;
                  color: #202124;
                  line-height: 1.5;
                  overflow: hidden;
                  text-overflow: ellipsis;
                  display: -webkit-box;
                  -webkit-line-clamp: 2;
                  -webkit-box-orient: vertical;
                }
              }

              &.col-date {
                .date-badge {
                  display: inline-block;
                  padding: 4px 8px;
                  background: #e8f0fe;
                  color: #1967d2;
                  border-radius: 4px;
                  font-size: 12px;
                  font-weight: 500;
                }

                .date-unknown {
                  color: #9aa0a6;
                  font-size: 12px;
                }
              }

              &.col-link {
                .link-url {
                  display: inline-flex;
                  align-items: center;
                  gap: 4px;
                  font-size: 13px;
                  font-weight: 400;
                  max-width: 100%;

                  .link-url-text {
                    display: inline-block;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;
                    max-width: 100%;
                  }
                }
              }
            }

            &:last-child td {
              border-bottom: none;
            }
          }
        }
      }
    }
  }
}

// 关键词搜索结果单元格样式
.search-result-cell {
  .result-title-link {
    font-size: 15px;
    font-weight: 500;
    line-height: 1.4;
    margin-bottom: 6px;
    display: block;
  }

  .result-snippet {
    font-size: 13px;
    color: #5f6368;
    line-height: 1.5;
    margin-bottom: 6px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .result-url {
    font-size: 12px;
    color: #9aa0a6;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
}

.col-domain {
  width: 100px;
  text-align: center;
}

.col-score {
  width: 80px;
  text-align: center;

  .score-badge {
    display: inline-block;
    padding: 4px 10px;
    background: linear-gradient(135deg, #fbbc04 0%, #f9a825 100%);
    color: white;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 600;
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;

  .crawl-progress-info {
    flex: 1;
    display: flex;
    align-items: center;
    gap: 8px;
    color: #1a73e8;
    font-size: 14px;
    
    .el-icon {
      font-size: 18px;
    }
  }

  .el-button {
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;

    .el-icon {
      margin-right: 6px;
    }
  }
}

// 知识库选择器样式
.knowledge-base-section {
  background: #f0f7ff;
  border: 1px solid #d0e3ff;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;

  .section-title {
    color: #1967d2;
  }
}

.kb-selector {
  .kb-hint {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 10px;
    font-size: 13px;
    color: #5f6368;

    .el-icon {
      color: #9aa0a6;
    }
  }
}

.kb-option {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 0;

  .kb-option-icon {
    width: 28px;
    height: 28px;
    min-width: 28px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    flex-shrink: 0;

    .el-icon {
      font-size: 16px;
    }
  }

  .kb-option-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
    overflow: hidden;
    flex: 1;
    min-width: 0;

    .kb-option-name {
      font-size: 14px;
      font-weight: 500;
      color: #202124;
    }

    .kb-option-desc {
      font-size: 12px;
      color: #9aa0a6;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }

  .kb-option-name {
    font-size: 14px;
    color: #202124;
  }
}

// 关键词搜索结果中的知识库选择栏
.kb-selector-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #f0f7ff;
  border: 1px solid #d0e3ff;
  border-radius: 8px;
  margin-bottom: 16px;

  .kb-selector-label {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 14px;
    font-weight: 500;
    color: #1967d2;

    .el-icon {
      font-size: 18px;
    }
  }
}

.live-findings {
  display: flex;
  gap: 16px;
  margin-top: 16px;
  
  .finding-column {
    flex: 1;
    background: #f8f9fa;
    border-radius: 8px;
    padding: 12px;
    
    .col-header {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      font-weight: 600;
      color: #5f6368;
      margin-bottom: 8px;
    }
    
    .finding-list {
      max-height: 150px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 6px;
      
      .finding-item {
        background: white;
        padding: 6px 10px;
        border-radius: 4px;
        font-size: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
        border: 1px solid #e8e8e8;
        
        &.issue {
          border-left: 3px solid #ea4335;
          .tag {
            background: #fce8e6;
            color: #ea4335;
            padding: 1px 4px;
            border-radius: 3px;
            font-size: 10px;
          }
        }
        
        &.link {
           border-left: 3px solid #f9ab00;
        }
        
        .text {
           overflow: hidden;
           text-overflow: ellipsis;
           white-space: nowrap;
           color: #333;
        }
      }
      
      .empty-text {
        color: #999;
        text-align: center;
        padding: 10px;
        font-size: 12px;
      }
    }
  }
}

.media-login-container {
  padding: 10px;
  
  .platform-item {
    display: flex;
    align-items: center;
    padding: 16px;
    background: #f8f9fa;
    border-radius: 12px;
    margin-bottom: 20px;
    border: 1px solid #e8eaed;
    transition: all 0.3s;
    
    &.active {
      background: #f0fdf4;
      border-color: #bbf7d0;
    }
    
    .platform-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24px;
      margin-right: 16px;
    }
    
    .platform-info {
      flex: 1;
      
      .platform-name {
        font-size: 16px;
        font-weight: 500;
        color: #202124;
        margin-bottom: 4px;
      }
    }
  }
  
  .login-tips {
    margin-top: 16px;
  }
}
</style>

<!-- 非scoped样式，用于修复Element Plus下拉选项的样式 -->
<style lang="scss">
// 修复知识库下拉选项图标显示不全的问题
.el-select-dropdown {
  .el-select-dropdown__item {
    height: auto;
    padding: 8px 12px;
    line-height: normal;
    
    .kb-option {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 4px 0;
      width: 100%;

      .kb-option-icon {
        width: 28px;
        height: 28px;
        min-width: 28px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        flex-shrink: 0;

        .el-icon {
          font-size: 16px;
        }
      }

      .kb-option-info {
        display: flex;
        flex-direction: column;
        gap: 2px;
        overflow: hidden;
        flex: 1;
        min-width: 0;

        .kb-option-name {
          font-size: 14px;
          font-weight: 500;
          color: #202124;
        }

        .kb-option-desc {
          font-size: 12px;
          color: #9aa0a6;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }

      .kb-option-name {
        font-size: 14px;
        color: #202124;
      }
    }
  }
}

// 全局灰色滚动条样式
.el-dialog {
  .el-dialog__body {
    // 对话框内容区域的滚动条
    &::-webkit-scrollbar {
      width: 6px;
    }
    &::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 3px;
    }
    &::-webkit-scrollbar-thumb {
      background: #c1c1c1;
      border-radius: 3px;
      &:hover {
        background: #a8a8a8;
      }
    }
  }
}

// 预览容器内的滚动条
.preview-container {
  max-height: 60vh;
  overflow-y: auto;
  
  &::-webkit-scrollbar {
    width: 6px;
  }
  &::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 3px;
  }
  &::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 3px;
    &:hover {
      background: #a8a8a8;
    }
  }
}

// 天蓝色按钮样式 - 纯蓝色
.sky-blue-btn {
  background: #4285f4 !important;
  background-color: #4285f4 !important;
  border-color: #4285f4 !important;
  color: white !important;
  background-image: none !important;
  
  &:hover, &:focus {
    background: #5a9cf5 !important;
    background-color: #5a9cf5 !important;
    border-color: #5a9cf5 !important;
    background-image: none !important;
  }
  
  &:active {
    background: #3367d6 !important;
    background-color: #3367d6 !important;
    border-color: #3367d6 !important;
    background-image: none !important;
  }
}

// 白色背景蓝色字体按钮
.white-blue-btn {
  background: white !important;
  background-color: white !important;
  border: 1px solid #4285f4 !important;
  color: #4285f4 !important;
  
  &:hover, &:focus {
    background: #f0f7ff !important;
    background-color: #f0f7ff !important;
    border-color: #4285f4 !important;
    color: #4285f4 !important;
  }
  
  &:active {
    background: #e1effe !important;
    background-color: #e1effe !important;
  }
  
  &.is-disabled {
    border-color: #a0cfff !important;
    color: #a0cfff !important;
    background: white !important;
  }
}

// Element Plus 按钮覆盖 - 确保纯蓝色
.el-button.sky-blue-btn {
  background: #4285f4 !important;
  background-color: #4285f4 !important;
  border-color: #4285f4 !important;
  color: white !important;
  background-image: none !important;
  
  &:hover, &:focus {
    background: #5a9cf5 !important;
    background-color: #5a9cf5 !important;
    border-color: #5a9cf5 !important;
    background-image: none !important;
  }
  
  &:active {
    background: #3367d6 !important;
    background-color: #3367d6 !important;
    border-color: #3367d6 !important;
    background-image: none !important;
  }
}

// 子域名确认对话框样式
.subdomain-confirm-content {
  .confirm-info {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    margin-bottom: 24px;
    padding: 16px;
    background: #f0f7ff;
    border-radius: 8px;
    
    .confirm-icon {
      font-size: 32px;
      color: #4285f4;
      flex-shrink: 0;
    }
    
    .confirm-text {
      p {
        margin: 0 0 8px 0;
        font-size: 15px;
        color: #333;
        
        strong {
          color: #4285f4;
          font-weight: 600;
        }
      }
      
      .confirm-tip {
        color: #666;
        font-size: 14px;
        margin-bottom: 0;
      }
    }
  }
  
  .subdomain-option {
    padding: 16px;
    background: #fafafa;
    border-radius: 8px;
    border: 1px solid #e8e8e8;
    
    .option-label {
      font-size: 15px;
      font-weight: 500;
      color: #333;
    }
    
    .option-hint {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      margin-top: 12px;
      padding-left: 24px;
      color: #888;
      font-size: 13px;
      
      .el-icon {
        flex-shrink: 0;
        margin-top: 2px;
      }
    }
    
    .option-warning {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 12px;
      padding: 10px 12px 10px 24px;
      background: #fff7e6;
      border-radius: 6px;
      color: #d48806;
      font-size: 13px;
      
      .el-icon {
        flex-shrink: 0;
      }
    }
  }
}

// 安全扫描仪表盘样式
.scan-dashboard {
  padding: 10px;

  .dashboard-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    
    .scan-status-indicator {
      display: flex;
      align-items: center;
      gap: 12px;
      color: #1a73e8;
      font-size: 18px;
      font-weight: 600;
      
      .el-icon {
        font-size: 24px;
        &.rotating {
          animation: rotate 1.5s linear infinite;
        }
      }
    }
    
    .current-url-display {
      display: flex;
      align-items: center;
      gap: 8px;
      max-width: 60%;
      background: #f1f3f4;
      padding: 6px 12px;
      border-radius: 16px;
      
      .label {
        font-size: 12px;
        color: #5f6368;
        white-space: nowrap;
      }
      
      .url {
        font-size: 13px;
        color: #1a73e8;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
  }
  
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 24px;
    
    .stat-card {
      background: white;
      border-radius: 12px;
      padding: 20px;
      display: flex;
      align-items: center;
      gap: 16px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      transition: all 0.3s ease;
      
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
        flex: 1;
        .stat-value {
          font-size: 28px;
          font-weight: 700;
          line-height: 1.2;
          margin-bottom: 4px;
        }
        .stat-label {
          font-size: 13px;
          color: #5f6368;
        }
      }
      
      &.blue {
        border: 1px solid #e8f0fe;
        .icon-wrapper {
          background: #e8f0fe;
          color: #1a73e8;
        }
        .stat-value { color: #1a73e8; }
        &:hover { box-shadow: 0 4px 12px rgba(26, 115, 232, 0.15); }
      }
      
      &.red {
        border: 1px solid #fce8e6;
        .icon-wrapper {
          background: #fce8e6;
          color: #ea4335;
        }
        .stat-value { color: #ea4335; }
        &:hover { box-shadow: 0 4px 12px rgba(234, 67, 53, 0.15); }
      }
      
      &.clickable {
        cursor: pointer;
        &:hover { transform: translateY(-2px); }
        
        &.active.blue { background: #e8f0fe; border-color: #1a73e8; border-width: 2px; }
        &.active.red { background: #fce8e6; border-color: #ea4335; border-width: 2px; }
        &.active.orange { background: #fef7e0; border-color: #f9ab00; border-width: 2px; }
      }
    }
  }
  
  // 详情列表面板
  .scan-details-tabs {
    background: #fff;
    border: 1px solid #e8eaed;
    border-radius: 8px;
    padding: 16px;
    margin-top: 16px;
    
    .col-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
      font-weight: 600;
      color: #5f6368;
    }
    
    .finding-list.full-width {
      max-height: 350px;
      overflow-y: auto;
      
      .finding-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 12px;
        background: #f8f9fa;
        margin-bottom: 8px;
        border-radius: 6px;
        font-size: 13px;
        
        .index {
          color: #9aa0a6;
          font-family: monospace;
          min-width: 24px;
        }
        
        .text {
          flex: 1;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          color: #333;
        }
        
        .tag {
          padding: 2px 6px;
          border-radius: 4px;
          background: #333;
          color: #fff;
          font-size: 11px;
        }
        
        .severity-tag {
          margin-left: auto;
        }
        
        &.page { border-left: 3px solid #1a73e8; }
        &.issue { border-left: 3px solid #ea4335; }
        &.link { border-left: 3px solid #f9ab00; }
      }
      
      .empty-text {
        text-align: center;
        color: #999;
        padding: 20px;
      }
    }
  }
  
  .scan-progress-bar {
    background: #f8f9fa;
    padding: 16px;
    border-radius: 12px;
    
    .progress-info {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      font-size: 13px;
      color: #5f6368;
      font-weight: 500;
    }
  }
}

// 结果概览卡片 (与 stats-grid 类似但用于结果页)
.result-overview-cards {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 24px;
  
  .overview-card {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dadce0;
    position: relative;
    overflow: hidden;
    
    .card-title {
      font-size: 14px;
      color: #5f6368;
      margin-bottom: 12px;
    }
    
    .card-num {
      font-size: 36px;
      font-weight: 600;
      color: #202124;
      z-index: 1;
      position: relative;
    }
    
    .card-icon {
      position: absolute;
      right: -10px;
      bottom: -10px;
      font-size: 80px;
      opacity: 0.1;
      transform: rotate(-15deg);
    }
    
    &.total-scanned {
      border-color: #d2e3fc;
      background: linear-gradient(to bottom right, white, #f8faff);
      .card-num { color: #1a73e8; }
      .card-icon { color: #1a73e8; }
    }
    
    &.issues-found {
      border-color: #fad2cf;
      background: linear-gradient(to bottom right, white, #fff8f8);
      .card-num { color: #ea4335; }
      .card-icon { color: #ea4335; }
      
      &.has-issues {
        background: #fce8e6;
        border-color: #ea4335;
      }
    }
    
    &.external-links {
      border-color: #fce8b2;
      background: linear-gradient(to bottom right, white, #fffcf6);
      .card-num { color: #f9ab00; }
      .card-icon { color: #f9ab00; }
    }
  }
}

// 关键词搜索结果弹窗样式
.keyword-dialog-content,
.security-dialog-content {
  .result-header-inline {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    padding-bottom: 16px;
    border-bottom: 1px solid #f1f3f4;
    flex-wrap: wrap;
    
    .result-query-text {
      display: flex;
      align-items: center;
      gap: 6px;
      color: #5f6368;
      font-size: 14px;
      margin-left: auto;
    }
  }
  
  .search-results-list.dialog-list {
    max-height: 400px;
    overflow-y: auto;
    
    &::-webkit-scrollbar {
      width: 6px;
    }
    &::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 3px;
    }
    &::-webkit-scrollbar-thumb {
      background: #c1c1c1;
      border-radius: 3px;
    }
  }
  
  .security-issues.dialog-issues {
    max-height: 300px;
    overflow-y: auto;
    
    &::-webkit-scrollbar {
      width: 6px;
    }
    &::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 3px;
    }
    &::-webkit-scrollbar-thumb {
      background: #c1c1c1;
      border-radius: 3px;
    }
  }
  
  .external-links-list.dialog-links {
    max-height: 200px;
    overflow-y: auto;
    
    &::-webkit-scrollbar {
      width: 6px;
    }
    &::-webkit-scrollbar-track {
      background: #f1f1f1;
      border-radius: 3px;
    }
    &::-webkit-scrollbar-thumb {
      background: #c1c1c1;
      border-radius: 3px;
    }
  }
}

// 弹窗内的批量操作栏
.keyword-dialog-content .batch-actions {
  display: flex;
  align-items: center;
  gap: 24px; // 增加间距
  margin-bottom: 24px;
}
.keyword-dialog-content .kb-selector-bar {
  margin-bottom: 16px;
}

// 弹窗内的搜索结果项
.keyword-dialog-content .search-result-item {
  display: flex; // 确保是flex布局
  gap: 16px; // 勾选框和内容的间距
  align-items: flex-start; // 顶部对齐
  padding: 20px;
  margin-bottom: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e8eaed;
  
  &:hover {
    border-color: #4285f4;
    background: white;
    box-shadow: 0 4px 12px rgba(66, 133, 244, 0.1);
  }
  
  &.selected {
    background: #e8f0fe;
    border-color: #4285f4;
  }
}

// 安全扫描弹窗内的样式
.security-dialog-content {
  .security-summary {
    margin-bottom: 20px;
  }
  
  .issues-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  
  .issue-item {
    padding: 16px;
    background: #f8f9fa;
    border-radius: 8px;
    border-left: 4px solid #e8eaed;
    
    &.critical {
      border-left-color: #dc3545;
      background: #fff5f5;
    }
    &.high {
      border-left-color: #fd7e14;
      background: #fff8f0;
    }
    &.medium {
      border-left-color: #ffc107;
      background: #fffbf0;
    }
    &.low {
      border-left-color: #28a745;
      background: #f0fff4;
    }
  }
  
  .scan-footer {
    margin-top: 20px;
    padding-top: 16px;
    border-top: 1px solid #f1f3f4;
    display: flex;
    align-items: center;
    gap: 8px;
    color: #5f6368;
    font-size: 13px;
  }
}
</style>
