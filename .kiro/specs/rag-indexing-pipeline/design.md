# Design Document: RAG Indexing Pipeline

## Overview

本设计文档描述了一个参考 Dify 和 RAGFlow 实现的 RAG 文档索引管道。核心目标是解决当前嵌入处理一直转圈没进度的问题，通过 Celery 任务队列实现可靠的异步处理，并提供详细的多阶段进度反馈。

### 设计原则

1. **可靠性优先** - 使用 Celery 任务队列确保任务不会因请求结束而丢失
2. **可观测性** - 提供详细的处理阶段和进度信息
3. **容错性** - 支持失败重试和部分成功
4. **向后兼容** - 保持现有 API 接口，仅扩展功能

## Architecture

```mermaid
graph TB
    subgraph Frontend
        UI[知识库页面]
        Poll[进度轮询]
    end
    
    subgraph Backend API
        API[FastAPI Endpoints]
        TaskAPI[任务管理 API]
    end
    
    subgraph Task Queue
        Celery[Celery Worker]
        Redis[(Redis Broker)]
    end
    
    subgraph Processing Pipeline
        Parser[文档解析器]
        Cleaner[文本清洗器]
        Splitter[分段器]
        Embedder[向量化服务]
    end
    
    subgraph Storage
        DB[(PostgreSQL)]
        Qdrant[(Qdrant)]
        StatusCache[(Redis Cache)]
    end
    
    UI -->|启动任务| API
    API -->|提交任务| Redis
    Redis -->|分发任务| Celery
    Celery -->|执行| Parser
    Parser --> Cleaner
    Cleaner --> Splitter
    Splitter --> Embedder
    Embedder -->|存储向量| Qdrant
    Celery -->|更新状态| StatusCache
    Poll -->|查询状态| TaskAPI
    TaskAPI -->|读取状态| StatusCache
```

## Components and Interfaces

### 1. IndexingTask (Celery 任务)

```python
@celery_app.task(bind=True, max_retries=3)
def indexing_task(
    self,
    task_id: str,
    knowledge_base_id: str,
    document_ids: List[str],
    config: IndexingConfig
) -> IndexingResult:
    """
    文档索引 Celery 任务
    
    Args:
        task_id: 任务唯一标识
        knowledge_base_id: 知识库ID
        document_ids: 待处理文档ID列表
        config: 索引配置
        
    Returns:
        IndexingResult: 处理结果
    """
    pass
```

### 2. ProgressTracker (进度追踪器)

```python
class ProgressTracker:
    """进度追踪器 - 使用 Redis 存储状态"""
    
    def __init__(self, redis_client: Redis, task_id: str):
        self.redis = redis_client
        self.task_id = task_id
        self.key = f"indexing:progress:{task_id}"
    
    def update_stage(self, stage: str, message: str = "") -> None:
        """更新当前阶段"""
        pass
    
    def update_progress(
        self, 
        processed: int, 
        total: int,
        current_item: str = ""
    ) -> None:
        """更新处理进度"""
        pass
    
    def set_error(self, error: str, stage: str) -> None:
        """记录错误"""
        pass
    
    def get_status(self) -> ProgressStatus:
        """获取当前状态"""
        pass
```

### 3. DocumentProcessor (文档处理器)

```python
class DocumentProcessor:
    """文档处理器 - 负责解析、清洗、分段"""
    
    def parse(self, content: bytes, filename: str) -> str:
        """解析文档内容"""
        pass
    
    def clean(self, text: str, config: CleaningConfig) -> str:
        """清洗文本"""
        pass
    
    def split(self, text: str, config: SplittingConfig) -> List[Chunk]:
        """分段文本"""
        pass
```

### 4. API Endpoints

```python
# 启动索引任务
POST /api/knowledge-bases/{kb_id}/indexing/start
Request: { "document_ids": ["doc1", "doc2"] }  # 可选，不传则处理全部
Response: { "task_id": "xxx", "status": "queued", "total": 10 }

# 获取任务状态
GET /api/knowledge-bases/{kb_id}/indexing/status/{task_id}
Response: {
    "task_id": "xxx",
    "status": "indexing",  # waiting, parsing, cleaning, splitting, indexing, completed, failed
    "stage_message": "正在向量化第 5/10 个分段",
    "progress": {
        "total_documents": 3,
        "processed_documents": 2,
        "total_chunks": 100,
        "processed_chunks": 45,
        "percentage": 45
    },
    "timing": {
        "started_at": "2026-01-04T10:00:00Z",
        "parsing_completed_at": "2026-01-04T10:00:30Z",
        "cleaning_completed_at": "2026-01-04T10:00:35Z",
        "splitting_completed_at": "2026-01-04T10:00:40Z",
        "estimated_remaining_seconds": 30
    },
    "error": null
}

# 重试失败任务
POST /api/knowledge-bases/{kb_id}/indexing/retry/{task_id}
Response: { "task_id": "new_task_id", "status": "queued" }

# 取消任务
POST /api/knowledge-bases/{kb_id}/indexing/cancel/{task_id}
Response: { "success": true }
```

## Data Models

### ProgressStatus (进度状态)

```python
class IndexingStage(str, Enum):
    WAITING = "waiting"      # 等待处理
    PARSING = "parsing"      # 解析文档
    CLEANING = "cleaning"    # 清洗文本
    SPLITTING = "splitting"  # 分段
    INDEXING = "indexing"    # 向量化
    COMPLETED = "completed"  # 完成
    FAILED = "failed"        # 失败

class ProgressStatus(BaseModel):
    task_id: str
    knowledge_base_id: str
    status: IndexingStage
    stage_message: str = ""
    
    # 进度信息
    total_documents: int = 0
    processed_documents: int = 0
    total_chunks: int = 0
    processed_chunks: int = 0
    failed_chunks: int = 0
    percentage: float = 0.0
    
    # 时间信息
    started_at: Optional[datetime] = None
    parsing_completed_at: Optional[datetime] = None
    cleaning_completed_at: Optional[datetime] = None
    splitting_completed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    estimated_remaining_seconds: Optional[int] = None
    
    # 错误信息
    error: Optional[str] = None
    error_stage: Optional[str] = None
```

### IndexingConfig (索引配置)

```python
class IndexingConfig(BaseModel):
    # 分段配置
    max_tokens: int = 500
    overlap_tokens: int = 50
    
    # 清洗配置
    remove_extra_spaces: bool = True
    remove_urls: bool = False
    
    # 向量化配置
    batch_size: int = 32
    embedding_model: str = "bge-large-zh-v1.5"
    
    # 重试配置
    max_retries: int = 3
    retry_delay: int = 5
```

### Chunk (文档分段)

```python
class Chunk(BaseModel):
    id: str
    document_id: str
    content: str
    token_count: int
    chunk_index: int
    metadata: Dict[str, Any] = {}
```

## Processing Pipeline Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Redis
    participant Celery
    participant Qdrant
    
    User->>Frontend: 点击"开始向量化"
    Frontend->>API: POST /indexing/start
    API->>Redis: 创建任务状态(waiting)
    API->>Redis: 提交 Celery 任务
    API-->>Frontend: 返回 task_id
    
    loop 轮询进度
        Frontend->>API: GET /indexing/status/{task_id}
        API->>Redis: 读取状态
        API-->>Frontend: 返回进度
        Frontend->>User: 更新进度条
    end
    
    Celery->>Redis: 更新状态(parsing)
    Celery->>Celery: 解析文档
    Celery->>Redis: 更新状态(cleaning)
    Celery->>Celery: 清洗文本
    Celery->>Redis: 更新状态(splitting)
    Celery->>Celery: 分段
    Celery->>Redis: 更新状态(indexing)
    
    loop 批量向量化
        Celery->>Qdrant: 存储向量
        Celery->>Redis: 更新进度
    end
    
    Celery->>Redis: 更新状态(completed)
    Frontend->>User: 显示完成
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Task Submission Returns Valid ID

*For any* valid knowledge base ID and document ID list, when submitting an indexing task, the response SHALL contain a non-empty task_id string and status field.

**Validates: Requirements 1.1, 1.2**

### Property 2: Status Values Are Valid

*For any* task status query, the returned status SHALL be one of: waiting, parsing, cleaning, splitting, indexing, completed, failed.

**Validates: Requirements 2.1**

### Property 3: Status Contains Required Fields

*For any* task status query, the response SHALL contain: task_id, status, total_documents, processed_documents, total_chunks, processed_chunks, percentage, and started_at fields.

**Validates: Requirements 2.2, 2.3, 3.1**

### Property 4: Failed Status Contains Error Info

*For any* task with status "failed", the response SHALL contain non-empty error and error_stage fields.

**Validates: Requirements 2.4, 6.1**

### Property 5: Chunk Token Count Within Limit

*For any* text input and max_tokens configuration, each chunk produced by the splitter SHALL have token_count less than or equal to max_tokens.

**Validates: Requirements 4.1**

### Property 6: Adjacent Chunks Have Overlap

*For any* text input with multiple chunks and overlap_tokens > 0, adjacent chunks SHALL share content equal to approximately overlap_tokens.

**Validates: Requirements 4.2**

### Property 7: Chunk Contains Required Metadata

*For any* chunk produced by the splitter, it SHALL contain: id, document_id, content, token_count, and chunk_index fields.

**Validates: Requirements 4.3, 4.4**

### Property 8: Progress Percentage Consistency

*For any* task status, the percentage SHALL equal (processed_chunks / total_chunks * 100) when total_chunks > 0, or 0 when total_chunks is 0.

**Validates: Requirements 3.1**

### Property 9: Partial Failure Continues Processing

*For any* batch of documents where some fail, the processed_documents count SHALL increase for successful documents, and failed_chunks SHALL track failures.

**Validates: Requirements 6.4**

### Property 10: Status Persistence Round Trip

*For any* progress status update, reading the status immediately after writing SHALL return equivalent data.

**Validates: Requirements 7.1**

## Error Handling

### 错误类型和处理策略

| 错误类型 | 处理策略 | 用户提示 |
|---------|---------|---------|
| Celery 不可用 | 回退到同步处理 | "任务队列不可用，将同步处理" |
| Embedding 服务超时 | 重试3次，然后降级单个处理 | "向量化服务响应慢，正在重试" |
| Embedding 服务不可用 | 标记失败，记录错误 | "向量化服务不可用，请检查配置" |
| 文档解析失败 | 跳过该文档，继续处理其他 | "文档 X 解析失败：原因" |
| Redis 不可用 | 使用内存缓存作为备选 | 无提示，内部降级 |
| 部分分段向量化失败 | 记录失败分段，继续处理 | "X 个分段处理失败" |

### 错误恢复流程

```mermaid
graph TD
    A[任务执行] --> B{是否成功?}
    B -->|是| C[更新状态为completed]
    B -->|否| D{重试次数 < 3?}
    D -->|是| E[等待后重试]
    E --> A
    D -->|否| F[标记为failed]
    F --> G[记录错误详情]
    G --> H[通知用户]
```

## Testing Strategy

### 单元测试

1. **ProgressTracker 测试**
   - 测试状态更新和读取
   - 测试 TTL 过期
   - 测试并发更新

2. **DocumentProcessor 测试**
   - 测试各种文档格式解析
   - 测试文本清洗规则
   - 测试分段边界情况

3. **API 端点测试**
   - 测试任务启动
   - 测试状态查询
   - 测试重试和取消

### 属性测试

使用 Hypothesis 库进行属性测试，每个属性至少运行 100 次迭代。

```python
# 示例：Property 5 - Chunk Token Count Within Limit
@given(
    text=st.text(min_size=100, max_size=10000),
    max_tokens=st.integers(min_value=50, max_value=1000)
)
def test_chunk_token_count_within_limit(text, max_tokens):
    """Feature: rag-indexing-pipeline, Property 5: Chunk Token Count Within Limit"""
    processor = DocumentProcessor()
    config = SplittingConfig(max_tokens=max_tokens)
    chunks = processor.split(text, config)
    
    for chunk in chunks:
        assert chunk.token_count <= max_tokens
```

### 集成测试

1. **端到端流程测试**
   - 从任务提交到完成的完整流程
   - 验证向量正确存储到 Qdrant

2. **故障恢复测试**
   - 模拟 Celery Worker 重启
   - 模拟 Embedding 服务中断
