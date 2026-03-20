# Design Document

## Overview

本设计文档描述了参考 Dify RAG 实现的知识库索引管道架构。Dify 的 RAG 引擎采用 ETL（Extract, Transform, Load）模式处理文档，包含完整的文档解析、清洗、分段、向量化和检索流程。

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Document Indexing Pipeline                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐     │
│  │ Extract  │ → │Transform │ → │ Splitting│ → │  Load    │     │
│  │ (解析)   │   │ (清洗)   │   │ (分段)   │   │ (索引)   │     │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘     │
│       │              │              │              │             │
│       ▼              ▼              ▼              ▼             │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐     │
│  │ Document │   │ Cleaned  │   │ Chunks   │   │ Vectors  │     │
│  │ Content  │   │ Text     │   │ Array    │   │ + Index  │     │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                     Retrieval Pipeline                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐     │
│  │  Query   │ → │ Vector   │ → │ Top-K    │ → │ Rerank   │     │
│  │ Embedding│   │ Search   │   │ Filter   │   │ (可选)   │     │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. IndexingRunner (索引运行器)

索引管道的入口点，协调整个 ETL 流程。

```python
class IndexingRunner:
    """
    索引运行器 - 参考 Dify 的 indexing_runner.py
    协调文档索引的完整 ETL 流程
    """
    
    async def run(
        self,
        task_id: str,
        knowledge_base_id: str,
        document_ids: List[str],
        config: IndexingConfig
    ) -> IndexingResult:
        """
        执行索引任务
        
        流程:
        1. Extract: 从数据库获取文档内容
        2. Transform: 清洗和预处理文本
        3. Split: 将文档分割成语义块
        4. Load: 生成向量并存储到向量数据库
        """
        pass
```

### 2. CleanProcessor (清洗处理器)

负责文本清洗和预处理。

```python
class CleanProcessor:
    """
    文本清洗处理器 - 参考 Dify 的 clean_process.py
    """
    
    def clean(
        self,
        text: str,
        config: CleanConfig
    ) -> str:
        """
        清洗文本内容
        
        处理:
        - 移除多余空白字符
        - 移除 URL 和邮箱（可选）
        - 移除特殊字符
        - 修复 Unicode 问题
        """
        pass
```

### 3. ChunkProcessor (分段处理器)

负责文档分段，支持通用模式和父子模式。

```python
class ChunkProcessor:
    """
    分段处理器 - 参考 Dify 的分段实现
    """
    
    def chunk_general(
        self,
        text: str,
        config: ChunkConfig
    ) -> List[Chunk]:
        """
        通用分段模式
        
        参数:
        - segment_identifier: 分段标识符（默认 \n\n）
        - max_segment_length: 最大分段长度
        - overlap_length: 重叠长度（10-25%）
        """
        pass
    
    def chunk_parent_child(
        self,
        text: str,
        config: ParentChildConfig
    ) -> List[ParentChunk]:
        """
        父子分段模式
        
        创建两层结构:
        - 父分段: 较大的文本单元（段落/全文）
        - 子分段: 较小的文本单元（句子）
        """
        pass
```

### 4. VectorIndexer (向量索引器)

负责向量生成和存储。

```python
class VectorIndexer:
    """
    向量索引器
    """
    
    async def index_chunks(
        self,
        chunks: List[Chunk],
        embedding_model: str,
        knowledge_base_id: str
    ) -> IndexingStats:
        """
        为分段生成向量并存储
        
        流程:
        1. 批量调用 Embedding API
        2. 存储向量到 Qdrant
        3. 更新知识库向量计数
        """
        pass
```

### 5. ProgressTracker (进度追踪器)

追踪索引任务的进度状态。

```python
class ProgressTracker:
    """
    进度追踪器 - 参考 Dify 的状态追踪
    """
    
    def update_stage(
        self,
        stage: IndexingStage,
        message: str
    ) -> None:
        """
        更新当前阶段
        
        阶段: waiting → parsing → cleaning → splitting → indexing → completed
        """
        pass
    
    def update_progress(
        self,
        processed: int,
        total: int,
        current_item: str
    ) -> None:
        """
        更新处理进度
        """
        pass
```

## Data Models

### IndexingConfig

```python
@dataclass
class IndexingConfig:
    """索引配置"""
    # 分段模式
    segment_mode: str = 'general'  # general, parent-child
    
    # 通用分段设置
    segment_identifier: str = '\n\n'
    max_segment_length: int = 500
    overlap_length: int = 50
    
    # 父子分段设置
    parent_chunk_type: str = 'paragraph'  # paragraph, fulltext
    parent_max_length: int = 500
    child_max_length: int = 200
    
    # 清洗设置
    remove_extra_spaces: bool = True
    remove_urls: bool = True
    
    # 向量化设置
    embedding_model: str = ''
    batch_size: int = 10
```

### Chunk

```python
@dataclass
class Chunk:
    """文档分段"""
    id: str                    # 唯一标识符
    document_id: str           # 所属文档ID
    content: str               # 分段内容
    chunk_index: int           # 分段索引
    total_chunks: int          # 总分段数
    metadata: Dict[str, Any]   # 元数据
    
    # 父子模式专用
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
```

### IndexingResult

```python
@dataclass
class IndexingResult:
    """索引结果"""
    task_id: str
    success: bool
    total_documents: int
    total_chunks: int
    processed_chunks: int
    failed_chunks: int
    message: str
    duration_seconds: float
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system.*

### Property 1: 分段完整性

*For any* 文档内容, 所有分段的内容合并后（考虑重叠）应该覆盖原始文档的所有内容

**Validates: Requirements 3.1, 3.2**

### Property 2: 分段长度约束

*For any* 分段, 其长度不应超过配置的最大分段长度

**Validates: Requirements 3.2**

### Property 3: 重叠一致性

*For any* 相邻的两个分段, 它们之间的重叠内容长度应该等于配置的重叠长度（除非分段本身较短）

**Validates: Requirements 3.3**

### Property 4: 向量数量一致性

*For any* 成功完成的索引任务, 知识库的向量计数应该等于成功处理的分段数量

**Validates: Requirements 5.4**

### Property 5: 进度单调递增

*For any* 索引任务, 进度百分比应该单调递增（不会回退）

**Validates: Requirements 6.3**

### Property 6: 父子关系完整性

*For any* 父子分段模式下的子分段, 其内容应该完全包含在对应的父分段中

**Validates: Requirements 4.3**

## Error Handling

### 1. 文档解析错误

- 如果文档内容为空，跳过该文档并记录警告
- 如果文档格式不支持，返回错误信息

### 2. Embedding API 错误

- 如果 API 返回 401，提示 API 密钥无效
- 如果 API 返回 404，提示模型未找到
- 如果连接超时，重试最多 3 次

### 3. 向量存储错误

- 如果 Qdrant 连接失败，记录错误并标记任务失败
- 如果单个分段存储失败，继续处理其他分段并记录失败数

## Testing Strategy

### 单元测试

1. 测试 CleanProcessor 的各种清洗规则
2. 测试 ChunkProcessor 的分段逻辑
3. 测试进度计算的正确性

### 属性测试

1. 分段完整性属性测试
2. 分段长度约束属性测试
3. 重叠一致性属性测试

### 集成测试

1. 完整的索引流程测试
2. 向量存储和检索测试
3. 进度追踪测试
