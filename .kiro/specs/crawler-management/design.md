# Design Document: 爬虫管理模块

## Overview

爬虫管理模块是一个完整的网页爬取任务管理系统，提供任务创建、配置、调度、监控和历史记录等功能。系统支持单页面和递归两种爬取模式，可配置爬取深度、URL数量限制、定时调度、URL过滤规则等参数。

## Architecture

```mermaid
graph TB
    subgraph Frontend
        UI[爬虫管理页面]
        TaskForm[任务表单组件]
        ConfigPanel[配置面板]
        MonitorPanel[监控面板]
        HistoryPanel[历史记录面板]
    end
    
    subgraph Backend API
        CrawlerAPI[/api/crawler]
        TaskAPI[任务管理API]
        ConfigAPI[配置API]
        HistoryAPI[历史API]
    end
    
    subgraph Services
        CrawlerService[爬虫服务]
        SchedulerService[调度服务]
        FilterService[URL过滤服务]
    end
    
    subgraph Storage
        DB[(PostgreSQL)]
        Redis[(Redis)]
    end
    
    UI --> CrawlerAPI
    TaskForm --> TaskAPI
    ConfigPanel --> ConfigAPI
    HistoryPanel --> HistoryAPI
    
    CrawlerAPI --> CrawlerService
    TaskAPI --> CrawlerService
    ConfigAPI --> CrawlerService
    HistoryAPI --> CrawlerService
    
    CrawlerService --> SchedulerService
    CrawlerService --> FilterService
    CrawlerService --> DB
    SchedulerService --> Redis
```

## Components and Interfaces

### 1. 后端API接口

#### 1.1 任务管理API

```python
# POST /api/crawler/tasks - 创建爬虫任务
class CreateTaskRequest(BaseModel):
    name: str                           # 任务名称
    target_url: str                     # 目标URL
    crawl_mode: str = "recursive"       # 爬取模式: single/recursive
    max_depth: int = 3                  # 最大深度 (1-10)
    max_pages: int = 50                 # 最大页面数 (1-1000)
    schedule: Optional[str] = None      # cron表达式
    schedule_preset: Optional[str] = None  # 预设周期: hourly/daily/weekly/monthly
    url_include_patterns: List[str] = []   # URL白名单
    url_exclude_patterns: List[str] = []   # URL黑名单
    request_interval: int = 1000        # 请求间隔(ms)
    concurrent_requests: int = 1        # 并发数
    run_immediately: bool = False       # 创建后立即执行

# PUT /api/crawler/tasks/{task_id} - 更新爬虫任务
class UpdateTaskRequest(BaseModel):
    name: Optional[str]
    crawl_mode: Optional[str]
    max_depth: Optional[int]
    max_pages: Optional[int]
    schedule: Optional[str]
    url_include_patterns: Optional[List[str]]
    url_exclude_patterns: Optional[List[str]]
    request_interval: Optional[int]
    concurrent_requests: Optional[int]

# PATCH /api/crawler/tasks/{task_id}/status - 更新任务状态
class UpdateStatusRequest(BaseModel):
    status: str  # active/paused

# DELETE /api/crawler/tasks/{task_id} - 删除任务

# GET /api/crawler/tasks - 获取任务列表
# GET /api/crawler/tasks/{task_id} - 获取任务详情
```

#### 1.2 全局配置API

```python
# GET /api/crawler/config - 获取全局配置
# PUT /api/crawler/config - 更新全局配置
class GlobalConfigRequest(BaseModel):
    default_crawl_mode: str = "recursive"
    default_max_depth: int = 3
    default_max_pages: int = 50
    default_request_interval: int = 1000
    default_concurrent_requests: int = 1
    default_url_exclude_patterns: List[str] = [
        "*.jpg", "*.png", "*.gif", "*.css", "*.js", "*.ico"
    ]
```

#### 1.3 历史记录API

```python
# GET /api/crawler/history - 获取爬取历史
class HistoryQuery(BaseModel):
    task_id: Optional[str]
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    page: int = 1
    page_size: int = 20

# GET /api/crawler/history/{history_id} - 获取历史详情
# GET /api/crawler/history/{history_id}/documents - 获取采集的文档列表
# GET /api/crawler/history/{history_id}/errors - 获取错误日志
```

### 2. 数据模型

#### 2.1 爬虫任务模型 (扩展)

```python
class CrawlerTask(Base):
    __tablename__ = "crawler_tasks"
    
    id = Column(UUID, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    target_url = Column(String(1000), nullable=False)
    
    # 爬取配置
    crawl_mode = Column(String(20), default='recursive')  # single/recursive
    max_depth = Column(Integer, default=3)
    max_pages = Column(Integer, default=50)
    
    # URL过滤
    url_include_patterns = Column(JSON, default=list)
    url_exclude_patterns = Column(JSON, default=list)
    
    # 请求控制
    request_interval = Column(Integer, default=1000)  # ms
    concurrent_requests = Column(Integer, default=1)
    
    # 调度配置
    schedule = Column(String(100))  # cron表达式
    schedule_preset = Column(String(20))  # hourly/daily/weekly/monthly
    next_run_time = Column(DateTime)
    
    # 状态
    status = Column(String(20), default='active')
    last_run_time = Column(DateTime)
    
    # 时间戳
    created_at = Column(DateTime, default=get_china_now)
    updated_at = Column(DateTime, default=get_china_now, onupdate=get_china_now)
```

#### 2.2 爬取历史模型

```python
class CrawlHistory(Base):
    __tablename__ = "crawl_history"
    
    id = Column(UUID, primary_key=True)
    task_id = Column(UUID, ForeignKey('crawler_tasks.id'))
    
    # 执行信息
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    status = Column(String(20))  # running/completed/failed/stopped
    
    # 统计
    pages_crawled = Column(Integer, default=0)
    documents_created = Column(Integer, default=0)
    documents_updated = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    
    # 详细日志
    crawled_urls = Column(JSON, default=list)
    error_logs = Column(JSON, default=list)
    skipped_urls = Column(JSON, default=list)
```

#### 2.3 全局配置模型

```python
class CrawlerConfig(Base):
    __tablename__ = "crawler_config"
    
    id = Column(Integer, primary_key=True)
    key = Column(String(100), unique=True)
    value = Column(JSON)
    updated_at = Column(DateTime, default=get_china_now, onupdate=get_china_now)
```

### 3. 前端组件

#### 3.1 任务列表页面

```vue
<!-- 任务列表表格 -->
<el-table :data="tasks">
  <el-table-column prop="name" label="任务名称" />
  <el-table-column prop="target_url" label="目标URL" />
  <el-table-column prop="crawl_mode" label="爬取模式">
    <template #default="{ row }">
      <el-tag :type="row.crawl_mode === 'recursive' ? 'primary' : 'info'">
        {{ row.crawl_mode === 'recursive' ? '递归爬取' : '单页面' }}
      </el-tag>
    </template>
  </el-table-column>
  <el-table-column prop="schedule_preset" label="执行周期" />
  <el-table-column prop="status" label="状态" />
  <el-table-column prop="next_run_time" label="下次执行" />
  <el-table-column label="操作">
    <!-- 编辑、触发、暂停/恢复、删除 -->
  </el-table-column>
</el-table>
```

#### 3.2 任务创建/编辑表单

```vue
<el-form :model="taskForm" label-width="120px">
  <!-- 基本信息 -->
  <el-form-item label="任务名称" required>
    <el-input v-model="taskForm.name" />
  </el-form-item>
  <el-form-item label="目标URL" required>
    <el-input v-model="taskForm.target_url" />
  </el-form-item>
  
  <!-- 爬取模式 -->
  <el-form-item label="爬取模式">
    <el-radio-group v-model="taskForm.crawl_mode">
      <el-radio value="single">单页面</el-radio>
      <el-radio value="recursive">递归爬取</el-radio>
    </el-radio-group>
  </el-form-item>
  
  <!-- 递归配置（仅递归模式显示） -->
  <template v-if="taskForm.crawl_mode === 'recursive'">
    <el-form-item label="最大深度">
      <el-slider v-model="taskForm.max_depth" :min="1" :max="10" show-input />
    </el-form-item>
    <el-form-item label="最大页面数">
      <el-input-number v-model="taskForm.max_pages" :min="1" :max="1000" />
    </el-form-item>
  </template>
  
  <!-- 定时配置 -->
  <el-form-item label="执行周期">
    <el-select v-model="taskForm.schedule_preset">
      <el-option label="不定时" value="" />
      <el-option label="每小时" value="hourly" />
      <el-option label="每天" value="daily" />
      <el-option label="每周" value="weekly" />
      <el-option label="每月" value="monthly" />
      <el-option label="自定义" value="custom" />
    </el-select>
  </el-form-item>
  <el-form-item v-if="taskForm.schedule_preset === 'custom'" label="Cron表达式">
    <el-input v-model="taskForm.schedule" placeholder="0 0 * * *" />
  </el-form-item>
  
  <!-- URL过滤 -->
  <el-form-item label="URL白名单">
    <el-input v-model="taskForm.url_include_patterns" type="textarea" 
              placeholder="每行一个规则，支持通配符 *" />
  </el-form-item>
  <el-form-item label="URL黑名单">
    <el-input v-model="taskForm.url_exclude_patterns" type="textarea" 
              placeholder="每行一个规则，支持通配符 *" />
  </el-form-item>
  
  <!-- 请求控制 -->
  <el-form-item label="请求间隔">
    <el-input-number v-model="taskForm.request_interval" :min="100" :max="10000" />
    <span class="unit">毫秒</span>
  </el-form-item>
  <el-form-item label="并发数">
    <el-input-number v-model="taskForm.concurrent_requests" :min="1" :max="10" />
  </el-form-item>
</el-form>
```

### 4. URL过滤服务

```python
class URLFilterService:
    """URL过滤服务"""
    
    # 默认排除的静态资源
    DEFAULT_EXCLUDE_PATTERNS = [
        r'.*\.(jpg|jpeg|png|gif|bmp|ico|svg)$',
        r'.*\.(css|js|woff|woff2|ttf|eot)$',
        r'.*\.(pdf|doc|docx|xls|xlsx|ppt|pptx)$',
        r'.*\.(zip|rar|7z|tar|gz)$',
        r'.*/static/.*',
        r'.*/assets/.*',
    ]
    
    def __init__(self, include_patterns: List[str], exclude_patterns: List[str]):
        self.include_patterns = self._compile_patterns(include_patterns)
        self.exclude_patterns = self._compile_patterns(
            exclude_patterns + self.DEFAULT_EXCLUDE_PATTERNS
        )
    
    def _compile_patterns(self, patterns: List[str]) -> List[re.Pattern]:
        """编译模式为正则表达式"""
        compiled = []
        for pattern in patterns:
            # 支持通配符转换
            if '*' in pattern and not pattern.startswith('^'):
                pattern = pattern.replace('.', r'\.').replace('*', '.*')
            compiled.append(re.compile(pattern, re.IGNORECASE))
        return compiled
    
    def should_crawl(self, url: str) -> bool:
        """判断URL是否应该爬取"""
        # 检查黑名单
        for pattern in self.exclude_patterns:
            if pattern.search(url):
                return False
        
        # 如果有白名单，必须匹配
        if self.include_patterns:
            for pattern in self.include_patterns:
                if pattern.search(url):
                    return True
            return False
        
        return True
```

### 5. 定时调度服务

```python
class SchedulerService:
    """定时调度服务"""
    
    PRESET_CRON = {
        'hourly': '0 * * * *',
        'daily': '0 0 * * *',
        'weekly': '0 0 * * 0',
        'monthly': '0 0 1 * *',
    }
    
    def get_cron_expression(self, preset: str = None, custom: str = None) -> str:
        """获取cron表达式"""
        if custom:
            return custom
        return self.PRESET_CRON.get(preset, '')
    
    def calculate_next_run(self, cron_expression: str) -> datetime:
        """计算下次执行时间"""
        from croniter import croniter
        cron = croniter(cron_expression, get_china_now())
        return cron.get_next(datetime)
    
    def validate_cron(self, expression: str) -> bool:
        """验证cron表达式"""
        try:
            from croniter import croniter
            croniter(expression)
            return True
        except:
            return False
```

## Data Models

### 数据库表结构

```sql
-- 爬虫任务表（扩展字段）
ALTER TABLE crawler_tasks ADD COLUMN crawl_mode VARCHAR(20) DEFAULT 'recursive';
ALTER TABLE crawler_tasks ADD COLUMN max_depth INTEGER DEFAULT 3;
ALTER TABLE crawler_tasks ADD COLUMN max_pages INTEGER DEFAULT 50;
ALTER TABLE crawler_tasks ADD COLUMN url_include_patterns JSON DEFAULT '[]';
ALTER TABLE crawler_tasks ADD COLUMN url_exclude_patterns JSON DEFAULT '[]';
ALTER TABLE crawler_tasks ADD COLUMN request_interval INTEGER DEFAULT 1000;
ALTER TABLE crawler_tasks ADD COLUMN concurrent_requests INTEGER DEFAULT 1;
ALTER TABLE crawler_tasks ADD COLUMN schedule_preset VARCHAR(20);

-- 爬取历史表
CREATE TABLE crawl_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id UUID REFERENCES crawler_tasks(id) ON DELETE CASCADE,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    status VARCHAR(20) DEFAULT 'running',
    pages_crawled INTEGER DEFAULT 0,
    documents_created INTEGER DEFAULT 0,
    documents_updated INTEGER DEFAULT 0,
    errors_count INTEGER DEFAULT 0,
    crawled_urls JSON DEFAULT '[]',
    error_logs JSON DEFAULT '[]',
    skipped_urls JSON DEFAULT '[]',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 全局配置表
CREATE TABLE crawler_config (
    id SERIAL PRIMARY KEY,
    key VARCHAR(100) UNIQUE NOT NULL,
    value JSON NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: 爬取模式行为正确性

*For any* 爬虫任务配置，当爬取模式为"single"时，爬取结果应只包含目标URL一个页面；当爬取模式为"recursive"时，爬取结果应包含目标URL及其发现的子链接。

**Validates: Requirements 1.1, 1.2**

### Property 2: 深度限制有效性

*For any* 递归爬取任务和任意深度设置(1-10)，爬取的所有URL的深度都不应超过设定的最大深度值。

**Validates: Requirements 2.1, 2.2**

### Property 3: 数量限制有效性

*For any* 爬取任务和任意数量限制(1-1000)，爬取的URL总数不应超过设定的最大数量值。

**Validates: Requirements 3.1, 3.2**

### Property 4: Cron表达式解析正确性

*For any* 有效的cron表达式或预设周期，计算的下次执行时间应该是当前时间之后的正确时间点。

**Validates: Requirements 4.2, 4.3, 4.5**

### Property 5: URL过滤规则正确性

*For any* URL和过滤规则配置，如果URL匹配黑名单则应被排除，如果有白名单则必须匹配白名单才能通过，默认静态资源应被排除。

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**

### Property 6: 任务配置持久化正确性

*For any* 任务创建或编辑操作，保存后重新读取的配置应与提交的配置完全一致（round-trip）。

**Validates: Requirements 6.1, 7.1**

### Property 7: 任务状态转换正确性

*For any* 任务状态转换操作（active↔paused），转换后的状态应正确反映，且暂停的任务不应被定时执行。

**Validates: Requirements 8.1, 8.2, 8.4**

### Property 8: 历史记录完整性

*For any* 完成的爬取任务，历史记录应包含完整的开始时间、结束时间、统计数据、爬取的URL列表和错误日志。

**Validates: Requirements 10.1, 10.2, 10.3, 10.4**

### Property 9: 配置边界值验证

*For any* 配置输入，深度(1-10)、数量(1-1000)、请求间隔(100-10000ms)、并发数(1-10)应在有效范围内，超出范围应被拒绝。

**Validates: Requirements 2.1, 3.1, 11.1, 11.3**

### Property 10: 全局默认配置应用

*For any* 新创建的任务，如果未指定某配置项，应自动使用全局默认配置值。

**Validates: Requirements 12.2, 12.3, 12.4**

## Error Handling

### 1. URL验证错误
- 无效URL格式：返回400错误，提示URL格式不正确
- URL不可访问：记录错误日志，继续处理其他URL

### 2. 配置验证错误
- 超出范围的配置值：返回400错误，提示有效范围
- 无效的cron表达式：返回400错误，提示格式错误

### 3. 任务执行错误
- 网络超时：记录错误，重试或跳过
- 403/401访问拒绝：记录并跳过，不再重试
- 任务运行中禁止编辑：返回409冲突错误

### 4. 数据库错误
- 任务名称重复：返回409错误
- 任务不存在：返回404错误

## Testing Strategy

### 单元测试
- URL过滤服务的模式匹配测试
- Cron表达式解析和下次执行时间计算测试
- 配置验证逻辑测试

### 属性测试
- 使用Hypothesis生成随机配置，验证边界值处理
- 生成随机URL和过滤规则，验证过滤逻辑
- 生成随机cron表达式，验证时间计算

### 集成测试
- 任务创建、编辑、删除流程测试
- 爬取执行和历史记录测试
- 定时调度触发测试

### 测试框架
- 后端：pytest + hypothesis
- 前端：vitest
