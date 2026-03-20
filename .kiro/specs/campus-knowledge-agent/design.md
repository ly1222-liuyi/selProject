# 设计文档

## 概述

校园知识问答Agent系统是一个分层架构的智能问答平台，通过爬虫技术构建统一知识库，结合语义检索、网络搜索和AI自动化操作三层检索策略，为高校师生提供准确、及时的政策咨询服务。

系统核心设计理念：
- **统一知识源**: 通过爬虫整合分散的政策信息到中心化知识库
- **智能检索分层**: 优先使用知识库，按需升级到网络搜索和实时网页操作
- **可观测性**: 用户可见的操作过程，增强信任度
- **可维护性**: 支持定期更新和内容管理

## 架构

系统采用微服务架构，主要包含以下核心模块：

```mermaid
graph TB
    User[用户] --> QueryAgent[查询Agent]
    Admin[管理员] --> CrawlerService[爬虫服务]
    
    QueryAgent --> RetrievalEngine[检索引擎]
    QueryAgent --> WebSearchService[网络搜索服务]
    QueryAgent --> PlaywrightMCP[Playwright MCP]
    
    RetrievalEngine --> KnowledgeBase[(知识库平台)]
    CrawlerService --> KnowledgeBase
    
    CrawlerService --> TargetWebsites[目标网站]
    PlaywrightMCP --> TargetWebsites
    
    KnowledgeBase --> MonitoringLog[监控与日志]
    QueryAgent --> MonitoringLog
    CrawlerService --> MonitoringLog
```

### 架构层次

1. **用户交互层**: 接收用户查询，展示答案和操作过程
2. **智能决策层**: Query Agent协调检索策略，选择最优信息源
3. **数据获取层**: 知识库检索、网络搜索、实时网页操作三种数据源
4. **数据存储层**: 知识库平台存储爬取的政策文档
5. **数据采集层**: 爬虫服务定期采集和更新政策信息
6. **监控运维层**: 日志记录、性能监控、告警通知

## 组件和接口

### 1. 知识库平台 (Knowledge_Base_Platform)

**职责**: 存储和管理政策文档，提供数据持久化能力

**数据模型**:
```typescript
interface PolicyDocument {
  id: string;
  title: string;
  content: string;
  summary: string;
  sourceUrl: string;
  sourceDepartment: string;
  sourceType: 'crawler' | 'web_search'; // 新增: 信息源类型
  publishDate: Date;
  crawlDate: Date;
  lastUpdateDate: Date;
  status: 'active' | 'expired' | 'archived';
  tags: string[];
  metadata: Record<string, any>;
}

interface CrawlerTask {
  id: string;
  name: string;
  targetUrl: string;
  crawlRules: CrawlRule[];
  schedule: string; // cron expression
  lastRunTime: Date;
  status: 'active' | 'paused' | 'failed';
}

interface CrawlRule {
  selector: string;
  extractFields: string[];
  followLinks: boolean;
  maxDepth: number;
}
```

**接口**:
```typescript
interface IKnowledgeBase {
  // 文档管理
  saveDocument(doc: PolicyDocument): Promise<string>;
  updateDocument(id: string, doc: Partial<PolicyDocument>): Promise<void>;
  getDocument(id: string): Promise<PolicyDocument | null>;
  deleteDocument(id: string): Promise<void>;
  
  // 批量操作
  batchSaveDocuments(docs: PolicyDocument[]): Promise<string[]>;
  markExpiredDocuments(beforeDate: Date): Promise<number>;
  
  // 爬虫任务管理
  saveCrawlerTask(task: CrawlerTask): Promise<string>;
  getCrawlerTask(id: string): Promise<CrawlerTask | null>;
  listCrawlerTasks(): Promise<CrawlerTask[]>;
  updateCrawlerTaskStatus(id: string, status: string): Promise<void>;
}
```

### 2. 爬虫服务 (Crawler_Service)

**职责**: 使用Crawl4AI按照配置规则抓取目标网站内容，提取政策文档并存储到知识库

**Crawl4AI优势**:
- AI驱动的智能内容提取，自动识别主要内容区域
- 支持JavaScript渲染的动态网页
- 内置LLM集成，可以理解页面结构并提取结构化数据
- 支持多种提取策略（CSS选择器、XPath、AI提取）
- 自动处理分页和链接跟踪

**核心组件**:
```typescript
interface ICrawlerService {
  // 任务执行
  executeCrawlTask(taskId: string): Promise<CrawlResult>;
  validateCrawlConfig(config: CrawlerTask): Promise<ValidationResult>;
  
  // 内容提取
  extractDocument(html: string, rules: CrawlRule[]): Promise<PolicyDocument>;
  detectDuplicates(doc: PolicyDocument): Promise<string | null>;
  
  // 错误处理
  retryFailedUrls(taskId: string): Promise<void>;
  logCrawlError(taskId: string, url: string, error: Error): Promise<void>;
}

interface CrawlResult {
  taskId: string;
  totalUrls: number;
  successCount: number;
  failedCount: number;
  documentsCreated: number;
  documentsUpdated: number;
  errors: CrawlError[];
  duration: number;
}

interface CrawlError {
  url: string;
  errorType: string;
  message: string;
  timestamp: Date;
}
```

**爬取策略**:
- 使用Crawl4AI进行智能内容提取，自动识别主要内容区域
- 支持JavaScript渲染的动态网页爬取
- 使用队列管理待爬取URL，支持优先级
- 实现请求限流，避免对目标网站造成压力
- 支持增量爬取，只更新变化的内容
- 使用内容指纹（hash）检测重复文档
- 利用AI能力自动提取结构化数据（标题、正文、日期等）

### 3. 检索引擎 (Retrieval_Engine)

**职责**: 在知识库中执行语义检索，返回相关度最高的文档

**核心组件**:
```typescript
interface IRetrievalEngine {
  // 检索
  search(query: string, options: SearchOptions): Promise<SearchResult[]>;
  
  // 查询理解
  analyzeQuery(query: string): Promise<QueryAnalysis>;
  extractKeywords(query: string): Promise<string[]>;
  
  // 相关度计算
  calculateRelevance(query: string, doc: PolicyDocument): Promise<number>;
  rankResults(results: SearchResult[]): SearchResult[];
}

interface SearchOptions {
  topK: number;
  minRelevanceScore: number;
  includeExpired: boolean;
  departments?: string[];
  sourceTypes?: ('crawler' | 'web_search')[]; // 新增: 按信息源类型过滤
  dateRange?: { start: Date; end: Date };
}

interface SearchResult {
  document: PolicyDocument;
  relevanceScore: number;
  matchedKeywords: string[];
  snippet: string;
  sourceType: 'crawler' | 'web_search'; // 新增: 信息源类型标识
}

interface QueryAnalysis {
  intent: string;
  keywords: string[];
  entities: { type: string; value: string }[];
  department?: string;
}
```

**检索策略**:
- 使用向量数据库（如Milvus或Qdrant）存储文档嵌入
- 结合BM25和语义向量检索的混合检索
- 查询扩展：同义词、相关术语
- 结果重排序：考虑时效性、来源权威性

### 4. 查询Agent (Query_Agent)

**职责**: 协调多层检索策略，生成最终答案

**核心组件**:
```typescript
interface IQueryAgent {
  // 主流程
  answerQuery(query: string, userId: string): Promise<Answer>;
  
  // 检索策略
  searchKnowledgeBase(query: string): Promise<SearchResult[]>;
  searchWeb(query: string): Promise<WebSearchResult[]>;
  automateWebOperation(query: string, targetUrl: string): Promise<WebOperationResult>;
  
  // 答案生成
  generateAnswer(query: string, sources: Source[]): Promise<Answer>;
  formatAnswer(answer: Answer): string;
}

interface Answer {
  content: string;
  sources: Source[];
  confidence: number;
  retrievalMethod: 'knowledge_base' | 'web_search' | 'playwright';
  timestamp: Date;
}

interface Source {
  type: 'document' | 'web' | 'live_operation';
  sourceType?: 'crawler' | 'web_search'; // 新增: 信息源类型(用于document类型)
  title: string;
  url: string;
  snippet: string;
  relevance: number;
}

interface WebOperationResult {
  success: boolean;
  extractedContent: string;
  operationSteps: OperationStep[];
  screenshots?: string[];
}

interface OperationStep {
  action: string;
  description: string;
  timestamp: Date;
}
```

**决策逻辑**:
```typescript
async function answerQuery(query: string): Promise<Answer> {
  // 第一层：知识库检索
  const kbResults = await searchKnowledgeBase(query);
  if (kbResults.length > 0 && kbResults[0].relevanceScore > THRESHOLD) {
    return generateAnswer(query, kbResults);
  }
  
  // 第二层：网络搜索
  const webResults = await searchWeb(query);
  if (webResults.length > 0) {
    return generateAnswer(query, webResults);
  }
  
  // 第三层：Playwright自动化操作
  const targetUrl = inferTargetUrl(query);
  if (targetUrl) {
    const operationResult = await automateWebOperation(query, targetUrl);
    if (operationResult.success) {
      return generateAnswer(query, [operationResult]);
    }
  }
  
  // 无法找到答案
  return {
    content: "抱歉，未能找到相关信息。建议您直接联系相关学院咨询。",
    sources: [],
    confidence: 0,
    retrievalMethod: 'knowledge_base',
    timestamp: new Date()
  };
}
```

### 5. 网络搜索服务 (Web_Search_Service)

**职责**: 当知识库无法满足查询时，调用外部搜索引擎

**接口**:
```typescript
interface IWebSearchService {
  search(query: string, options: WebSearchOptions): Promise<WebSearchResult[]>;
  filterResults(results: WebSearchResult[], criteria: FilterCriteria): WebSearchResult[];
}

interface WebSearchOptions {
  maxResults: number;
  language: string;
  region: string;
  dateRange?: { start: Date; end: Date };
}

interface WebSearchResult {
  title: string;
  url: string;
  snippet: string;
  publishDate?: Date;
  domain: string;
}
```

### 6. Playwright MCP服务

**职责**: 执行AI驱动的自动化网页操作，获取实时信息

**接口**:
```typescript
interface IPlaywrightMCP {
  // 操作执行
  executeOperation(instruction: OperationInstruction): Promise<WebOperationResult>;
  
  // 浏览器控制
  navigateTo(url: string): Promise<void>;
  click(selector: string): Promise<void>;
  type(selector: string, text: string): Promise<void>;
  scroll(direction: 'up' | 'down', amount: number): Promise<void>;
  
  // 内容提取
  extractText(selector: string): Promise<string>;
  extractStructuredData(schema: any): Promise<any>;
  takeScreenshot(): Promise<string>;
  
  // 状态管理
  getOperationProgress(): OperationProgress;
  cancelOperation(): Promise<void>;
}

interface OperationInstruction {
  targetUrl: string;
  goal: string;
  steps?: string[];
  maxDuration: number;
}

interface OperationProgress {
  currentStep: string;
  completedSteps: number;
  totalSteps: number;
  status: 'running' | 'completed' | 'failed';
}
```

### 7. 监控与日志模块

**职责**: 记录系统运行状态，提供监控和告警能力

**接口**:
```typescript
interface IMonitoringService {
  // 日志记录
  logCrawlActivity(activity: CrawlActivity): Promise<void>;
  logQueryActivity(activity: QueryActivity): Promise<void>;
  logError(error: SystemError): Promise<void>;
  
  // 查询日志
  queryLogs(filter: LogFilter): Promise<LogEntry[]>;
  
  // 性能监控
  recordMetric(metric: PerformanceMetric): Promise<void>;
  getMetrics(timeRange: TimeRange): Promise<PerformanceMetric[]>;
  
  // 告警
  checkAlerts(): Promise<Alert[]>;
  sendAlert(alert: Alert): Promise<void>;
}

interface CrawlActivity {
  taskId: string;
  urlCount: number;
  successRate: number;
  duration: number;
  timestamp: Date;
}

interface QueryActivity {
  userId: string;
  query: string;
  retrievalMethod: string;
  responseTime: number;
  success: boolean;
  timestamp: Date;
}

interface PerformanceMetric {
  name: string;
  value: number;
  unit: string;
  timestamp: Date;
  tags: Record<string, string>;
}
```

## 数据模型

### 核心实体关系

```mermaid
erDiagram
    PolicyDocument ||--o{ SearchResult : "appears in"
    PolicyDocument }o--|| CrawlerTask : "created by"
    CrawlerTask ||--o{ CrawlError : "generates"
    QueryActivity }o--|| Answer : "produces"
    Answer ||--o{ Source : "contains"
    Source }o--|| PolicyDocument : "references"
```

### 数据库设计

**文档表 (policy_documents)**:
- 主键: id (UUID)
- 索引: sourceUrl, publishDate, status, sourceDepartment
- 全文索引: title, content
- 向量索引: embedding (用于语义检索)

**爬虫任务表 (crawler_tasks)**:
- 主键: id (UUID)
- 索引: status, lastRunTime

**查询日志表 (query_logs)**:
- 主键: id (UUID)
- 索引: userId, timestamp, retrievalMethod
- 分区: 按月分区

**性能指标表 (performance_metrics)**:
- 主键: id (UUID)
- 索引: name, timestamp
- 时序数据库存储

## 正确性属性

*属性是一个特征或行为，应该在系统的所有有效执行中保持为真——本质上是关于系统应该做什么的形式化陈述。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

### 属性 1: 配置验证完整性
*对于任何* 爬虫配置输入，系统应该正确验证其有效性，拒绝无效配置（如空URL、无效的cron表达式）并接受有效配置。
**验证需求: 1.1**

### 属性 2: 文档字段完整性
*对于任何* 从HTML提取的政策文档，提取结果必须包含所有必需字段（标题、正文、来源URL、爬取时间），不能有缺失的必需字段。
**验证需求: 1.3**

### 属性 3: 文档存储往返一致性
*对于任何* 提取的政策文档，将其存储到知识库后再检索回来，应该得到内容等价的文档（往返属性）。
**验证需求: 1.4**

### 属性 4: 重复文档去重
*对于任何* 政策文档，如果存储两次相同内容（基于内容指纹），知识库中应该只有一个文档实例，且内容为最新版本。
**验证需求: 1.5**

### 属性 5: 爬虫错误处理
*对于任何* 爬取过程中的网络错误或访问失败，系统应该记录错误日志并将失败的URL加入重试队列。
**验证需求: 1.6**

### 属性 6: 查询关键词提取
*对于任何* 用户查询字符串，检索引擎应该能够提取出至少一个关键词或返回空关键词列表（对于无意义输入）。
**验证需求: 2.1**

### 属性 7: 检索结果排序正确性
*对于任何* 知识库检索结果，返回的文档列表应该按相关度评分降序排列，且当相关度相同时按发布时间降序排列（最新优先）。
**验证需求: 2.2, 2.5**

### 属性 8: 检索结果格式完整性
*对于任何* 检索返回的结果项，必须包含文档标题、摘要、来源URL和相关度评分这些必需字段。
**验证需求: 2.3**

### 属性 9: 检索策略降级顺序
*对于任何* 用户查询，Query Agent应该按照固定顺序尝试检索：首先知识库，如果无结果或相关度低则网络搜索，如果仍无结果则Playwright自动化操作。
**验证需求: 3.1, 3.3, 3.5**

### 属性 10: 有结果必生成答案
*对于任何* 检索渠道（知识库、网络搜索、Playwright）返回的非空结果，Query Agent必须生成包含内容的答案对象。
**验证需求: 3.2, 3.4**

### 属性 11: 答案来源标注完整性
*对于任何* 生成的答案，无论来自哪个检索渠道，都必须在答案中包含信息来源标注（来源类型、URL、标题等）。
**验证需求: 3.6, 6.3, 6.4**

### 属性 12: Playwright返回结构化数据
*对于任何* Playwright成功执行的操作，返回结果必须是结构化的数据对象，包含提取的内容和操作步骤列表。
**验证需求: 4.4**

### 属性 13: Playwright操作进度可见性
*对于任何* 使用Playwright的查询，生成的答案必须包含操作过程的关键步骤信息，使操作过程对用户可见。
**验证需求: 4.5, 6.5**

### 属性 14: Playwright超时错误处理
*对于任何* Playwright操作超时或失败的情况，系统应该返回包含错误信息的结果对象并终止操作，不应该无限等待。
**验证需求: 4.6**

### 属性 15: 增量更新一致性
*对于任何* 已存在于知识库的文档，当检测到源网站内容更新时，重新爬取应该更新知识库中的对应文档而不是创建新文档。
**验证需求: 5.2**

### 属性 16: 文档过期生命周期
*对于任何* 超过有效期的文档，系统应该将其标记为过期状态，且在检索时降低其相关度权重或从结果中排除。
**验证需求: 5.3, 5.4**

### 属性 17: 自然语言输入接受性
*对于任何* 字符串形式的用户输入，Query Agent应该能够接受并处理，不应该因为输入格式而拒绝查询。
**验证需求: 6.1**

### 属性 18: 答案结构化格式
*对于任何* 生成的答案，必须符合定义的结构化格式（包含content、sources、confidence、retrievalMethod、timestamp字段）。
**验证需求: 6.2**

### 属性 19: 操作日志记录完整性
*对于任何* 系统操作（爬虫任务、用户查询、错误事件），都必须生成相应的日志记录，包含操作类型、时间戳和关键参数。
**验证需求: 7.1, 7.2, 7.3**

### 属性 20: 性能告警触发
*对于任何* 超过阈值的性能指标异常（如响应时间过长、错误率过高），系统应该生成告警并发送通知。
**验证需求: 7.5**

### 属性 21: 信息源类型标记完整性
*对于任何* 存储到知识库的政策文档，必须包含有效的信息源类型标记（'crawler'或'web_search'），不能为空或未定义。
**验证需求: 8.1**

### 属性 22: 爬虫文档自动分类
*对于任何* 由爬虫服务存储的文档，其sourceType字段必须自动设置为'crawler'。
**验证需求: 8.2**

### 属性 23: 网络搜索文档自动分类
*对于任何* 从网络搜索结果存储的文档，其sourceType字段必须自动设置为'web_search'。
**验证需求: 8.3**

### 属性 24: 检索结果包含源类型
*对于任何* 检索返回的结果项，必须包含sourceType字段，标识该文档来自爬虫采集还是网络搜索。
**验证需求: 8.6**

### 属性 25: 答案标注信息源类型
*对于任何* 生成的答案，如果来源是知识库文档，必须在答案中明确标注该信息来自爬虫采集还是网络搜索。
**验证需求: 8.7**

### 属性 26: 信息源类型过滤正确性
*对于任何* 指定sourceTypes过滤条件的检索请求，返回的所有结果必须符合指定的信息源类型。
**验证需求: 8.5**



## 错误处理

### 爬虫服务错误处理

**网络错误**:
- 连接超时: 记录错误，将URL加入重试队列，使用指数退避策略
- HTTP错误 (4xx, 5xx): 根据状态码决定是否重试，记录详细错误信息
- DNS解析失败: 标记任务失败，通知管理员检查配置

**内容提取错误**:
- HTML解析失败: 记录原始HTML，标记为解析失败，跳过该URL
- 必需字段缺失: 使用默认值或标记为不完整，记录警告日志
- 编码问题: 尝试多种编码检测，失败则使用UTF-8并记录警告

**存储错误**:
- 数据库连接失败: 重试3次，失败则暂停任务并告警
- 写入冲突: 使用乐观锁重试，记录冲突详情
- 磁盘空间不足: 立即停止爬取，发送紧急告警

### 检索引擎错误处理

**查询错误**:
- 空查询: 返回空结果，不抛出异常
- 查询过长: 截断到最大长度，记录警告
- 特殊字符: 转义或过滤，确保查询安全

**向量数据库错误**:
- 连接失败: 降级到纯文本检索（BM25）
- 超时: 返回部分结果或空结果，记录性能问题
- 索引损坏: 触发索引重建，临时使用备份索引

**结果处理错误**:
- 文档不存在: 从结果中移除，记录数据不一致问题
- 相关度计算异常: 使用默认评分，记录异常详情

### Query Agent错误处理

**检索失败**:
- 知识库不可用: 直接尝试网络搜索
- 网络搜索失败: 尝试Playwright或返回友好错误消息
- 所有渠道失败: 返回明确的无法回答消息，建议用户联系相关部门

**答案生成错误**:
- LLM调用失败: 重试3次，失败则返回原始检索结果
- 答案格式化错误: 使用简单模板格式化，记录错误
- 超时: 返回部分答案或检索结果摘要

### Playwright MCP错误处理

**浏览器错误**:
- 启动失败: 重试一次，失败则返回错误
- 页面加载超时: 设置30秒超时，超时则终止操作
- JavaScript错误: 忽略页面JS错误，继续提取内容

**操作错误**:
- 元素不存在: 尝试等待元素出现（最多10秒），失败则跳过该步骤
- 操作超时: 记录当前进度，返回已提取的内容
- 验证码/登录墙: 检测到则返回错误，建议管理员配置认证

**资源限制**:
- 内存不足: 关闭浏览器，清理资源，返回错误
- 并发限制: 使用队列管理，限制同时运行的浏览器实例数

### 通用错误处理原则

1. **优雅降级**: 部分功能失败不影响整体服务
2. **详细日志**: 记录足够的上下文信息用于调试
3. **用户友好**: 向用户展示清晰的错误消息，避免技术术语
4. **自动恢复**: 临时错误自动重试，持久错误触发告警
5. **监控告警**: 关键错误立即通知，非关键错误定期汇总

## 测试策略

### 单元测试

单元测试用于验证特定示例、边缘情况和错误条件。重点测试：

**爬虫服务**:
- 配置验证逻辑（有效/无效配置）
- HTML解析和字段提取
- 重复检测算法
- 错误重试机制

**检索引擎**:
- 关键词提取算法
- 相关度计算函数
- 结果排序逻辑
- 空查询处理

**Query Agent**:
- 检索策略决策逻辑
- 答案格式化
- 来源标注
- 错误降级处理

**Playwright MCP**:
- 操作指令解析
- 内容提取逻辑
- 超时处理
- 进度跟踪

### 基于属性的测试

基于属性的测试用于验证跨所有输入的通用属性。每个测试应运行至少100次迭代。

**测试框架**: 根据实现语言选择：
- Python: Hypothesis
- TypeScript/JavaScript: fast-check
- Java: jqwik
- Go: gopter

**属性测试映射**:

每个正确性属性都应该有对应的基于属性的测试：

1. **属性1测试**: 生成随机配置（有效和无效），验证验证逻辑
   - 标签: **Feature: campus-knowledge-agent, Property 1: 配置验证完整性**

2. **属性2测试**: 生成随机HTML内容，验证提取字段完整性
   - 标签: **Feature: campus-knowledge-agent, Property 2: 文档字段完整性**

3. **属性3测试**: 生成随机文档，验证存储-检索往返一致性
   - 标签: **Feature: campus-knowledge-agent, Property 3: 文档存储往返一致性**

4. **属性4测试**: 生成随机文档，两次存储相同内容，验证去重
   - 标签: **Feature: campus-knowledge-agent, Property 4: 重复文档去重**

5. **属性5测试**: 模拟随机网络错误，验证错误记录和重试
   - 标签: **Feature: campus-knowledge-agent, Property 5: 爬虫错误处理**

6. **属性6测试**: 生成随机查询字符串，验证关键词提取
   - 标签: **Feature: campus-knowledge-agent, Property 6: 查询关键词提取**

7. **属性7测试**: 生成随机文档集合和查询，验证排序正确性
   - 标签: **Feature: campus-knowledge-agent, Property 7: 检索结果排序正确性**

8. **属性8测试**: 生成随机检索结果，验证字段完整性
   - 标签: **Feature: campus-knowledge-agent, Property 8: 检索结果格式完整性**

9. **属性9测试**: 模拟不同检索场景，验证降级顺序
   - 标签: **Feature: campus-knowledge-agent, Property 9: 检索策略降级顺序**

10. **属性10测试**: 生成随机检索结果，验证答案生成
    - 标签: **Feature: campus-knowledge-agent, Property 10: 有结果必生成答案**

11. **属性11测试**: 生成不同来源的答案，验证来源标注
    - 标签: **Feature: campus-knowledge-agent, Property 11: 答案来源标注完整性**

12. **属性12测试**: 模拟Playwright操作，验证返回数据结构
    - 标签: **Feature: campus-knowledge-agent, Property 12: Playwright返回结构化数据**

13. **属性13测试**: 生成Playwright答案，验证操作步骤可见性
    - 标签: **Feature: campus-knowledge-agent, Property 13: Playwright操作进度可见性**

14. **属性14测试**: 模拟超时场景，验证错误处理
    - 标签: **Feature: campus-knowledge-agent, Property 14: Playwright超时错误处理**

15. **属性15测试**: 模拟文档更新，验证增量更新逻辑
    - 标签: **Feature: campus-knowledge-agent, Property 15: 增量更新一致性**

16. **属性16测试**: 生成不同日期的文档，验证过期处理
    - 标签: **Feature: campus-knowledge-agent, Property 16: 文档过期生命周期**

17. **属性17测试**: 生成随机字符串输入，验证接受性
    - 标签: **Feature: campus-knowledge-agent, Property 17: 自然语言输入接受性**

18. **属性18测试**: 生成随机答案，验证结构化格式
    - 标签: **Feature: campus-knowledge-agent, Property 18: 答案结构化格式**

19. **属性19测试**: 执行随机操作，验证日志记录
    - 标签: **Feature: campus-knowledge-agent, Property 19: 操作日志记录完整性**

20. **属性20测试**: 模拟性能异常，验证告警触发
    - 标签: **Feature: campus-knowledge-agent, Property 20: 性能告警触发**

21. **属性21测试**: 生成随机文档，验证sourceType字段存在且有效
    - 标签: **Feature: campus-knowledge-agent, Property 21: 信息源类型标记完整性**

22. **属性22测试**: 模拟爬虫存储文档，验证sourceType自动设置为'crawler'
    - 标签: **Feature: campus-knowledge-agent, Property 22: 爬虫文档自动分类**

23. **属性23测试**: 模拟网络搜索存储文档，验证sourceType自动设置为'web_search'
    - 标签: **Feature: campus-knowledge-agent, Property 23: 网络搜索文档自动分类**

24. **属性24测试**: 生成随机检索结果，验证sourceType字段存在
    - 标签: **Feature: campus-knowledge-agent, Property 24: 检索结果包含源类型**

25. **属性25测试**: 生成不同源类型的答案，验证信息源标注
    - 标签: **Feature: campus-knowledge-agent, Property 25: 答案标注信息源类型**

26. **属性26测试**: 生成随机sourceTypes过滤条件，验证过滤正确性
    - 标签: **Feature: campus-knowledge-agent, Property 26: 信息源类型过滤正确性**

### 集成测试

集成测试验证组件间的交互：

- 端到端查询流程（用户查询 → 检索 → 答案生成）
- 爬虫到知识库的完整流程
- 多层检索策略的切换
- 监控和日志系统的集成

### 性能测试

- 并发查询处理能力（目标: 100 QPS）
- 大规模文档检索性能（目标: <500ms for 100万文档）
- 爬虫吞吐量（目标: 1000 pages/hour）
- Playwright操作延迟（目标: <10s per operation）

### 测试数据生成

**智能生成器设计**:
- 配置生成器: 生成有效和无效的爬虫配置
- HTML生成器: 生成包含政策内容的HTML页面
- 文档生成器: 生成符合schema的政策文档
- 查询生成器: 生成自然语言查询和边缘情况
- 错误场景生成器: 模拟各种错误条件

生成器应该智能地约束输入空间，例如：
- URL生成器只生成格式正确的URL
- 日期生成器生成合理的日期范围
- 文本生成器生成有意义的中文内容

## 技术栈建议

### 后端
- **语言**: Python 3.11+ (丰富的爬虫和NLP生态)
- **Web框架**: FastAPI (异步支持，自动API文档)
- **爬虫**: Crawl4AI (AI驱动的智能爬虫，支持JavaScript渲染和智能内容提取)
- **向量数据库**: Qdrant 或 Milvus
- **关系数据库**: PostgreSQL (存储文档元数据)
- **缓存**: Redis (查询缓存，任务队列)
- **任务调度**: Celery + Redis
- **LLM集成**: LangChain + OpenAI API

### 前端
- **框架**: React + TypeScript
- **UI组件**: Ant Design 或 Material-UI
- **状态管理**: Zustand 或 Redux Toolkit
- **实时通信**: WebSocket (展示Playwright操作进度)

### 基础设施
- **容器化**: Docker + Docker Compose
- **编排**: Kubernetes (生产环境)
- **监控**: Prometheus + Grafana
- **日志**: ELK Stack (Elasticsearch + Logstash + Kibana)
- **追踪**: Jaeger (分布式追踪)

### 开发工具
- **代码质量**: Ruff (Python linter), ESLint (TypeScript)
- **测试**: pytest + Hypothesis (Python), Jest + fast-check (TypeScript)
- **CI/CD**: GitHub Actions 或 GitLab CI
- **文档**: Swagger/OpenAPI, Docusaurus

## 部署架构

```mermaid
graph TB
    subgraph "用户层"
        WebUI[Web界面]
        API[API客户端]
    end
    
    subgraph "应用层"
        Gateway[API Gateway]
        QueryService[查询服务]
        CrawlerService[爬虫服务]
        AdminService[管理服务]
    end
    
    subgraph "数据层"
        PostgreSQL[(PostgreSQL)]
        Qdrant[(Qdrant向量库)]
        Redis[(Redis缓存)]
    end
    
    subgraph "外部服务"
        WebSearch[搜索引擎API]
        PlaywrightCluster[Playwright集群]
    end
    
    subgraph "监控层"
        Prometheus[Prometheus]
        Grafana[Grafana]
        ELK[ELK日志]
    end
    
    WebUI --> Gateway
    API --> Gateway
    Gateway --> QueryService
    Gateway --> AdminService
    
    QueryService --> Qdrant
    QueryService --> PostgreSQL
    QueryService --> Redis
    QueryService --> WebSearch
    QueryService --> PlaywrightCluster
    
    CrawlerService --> PostgreSQL
    CrawlerService --> Qdrant
    CrawlerService --> Redis
    
    QueryService --> Prometheus
    CrawlerService --> Prometheus
    QueryService --> ELK
    CrawlerService --> ELK
    
    Prometheus --> Grafana
```

## 安全考虑

1. **访问控制**: 管理员功能需要身份认证和授权
2. **输入验证**: 所有用户输入进行严格验证和清理
3. **爬虫限制**: 遵守robots.txt，实现请求限流
4. **数据隐私**: 敏感信息脱敏，符合数据保护法规
5. **API安全**: 使用HTTPS，实现rate limiting
6. **日志安全**: 避免记录敏感信息（密码、token等）

## 可扩展性设计

1. **水平扩展**: 无状态服务设计，支持多实例部署
2. **数据分片**: 大规模文档按学院或时间分片存储
3. **缓存策略**: 多层缓存（查询缓存、结果缓存、文档缓存）
4. **异步处理**: 爬虫和检索使用异步架构
5. **负载均衡**: 使用Nginx或云负载均衡器分发请求
