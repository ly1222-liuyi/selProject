# Requirements Document

## Introduction

本文档定义了参考 Dify RAG 实现的知识库索引管道需求。Dify 是一个成熟的 LLM 应用平台，其 RAG 引擎经过生产验证，提供了完整的文档索引和检索解决方案。

## Glossary

- **RAG**: Retrieval-Augmented Generation，检索增强生成
- **ETL**: Extract, Transform, Load，提取、转换、加载
- **Chunk**: 文档分段，将长文档分割成的小块
- **Embedding**: 向量嵌入，将文本转换为向量表示
- **Parent-Child Mode**: 父子分段模式，使用两层结构进行分段
- **Indexing_Pipeline**: 索引管道，文档处理的完整流程
- **Vector_Store**: 向量存储，存储文档向量的数据库
- **Reranking**: 重排序，对检索结果进行二次排序以提高准确性

## Requirements

### Requirement 1: ETL 索引管道

**User Story:** As a 系统管理员, I want 文档能够通过完整的 ETL 流程被处理, so that 文档内容能够被正确索引和检索。

#### Acceptance Criteria

1. WHEN 文档被上传到知识库 THEN THE Indexing_Pipeline SHALL 执行提取(Extract)阶段，从各种来源读取内容
2. WHEN 提取完成 THEN THE Indexing_Pipeline SHALL 执行转换(Transform)阶段，清洗和预处理文本
3. WHEN 转换完成 THEN THE Indexing_Pipeline SHALL 执行分段(Splitting)阶段，将内容分割成语义块
4. WHEN 分段完成 THEN THE Indexing_Pipeline SHALL 执行加载(Load)阶段，创建向量索引并存储

### Requirement 2: 文本清洗预处理

**User Story:** As a 知识库管理员, I want 文档内容在索引前被清洗, so that 无关内容不会影响检索质量。

#### Acceptance Criteria

1. WHEN 文档进入清洗阶段 THEN THE Clean_Processor SHALL 移除多余的空白字符和换行符
2. WHEN 文档包含 URL 或邮箱 THEN THE Clean_Processor SHALL 根据配置选择性移除这些内容
3. WHEN 文档包含特殊字符 THEN THE Clean_Processor SHALL 移除可能干扰处理的特殊字符
4. WHEN 文档包含 Unicode 问题 THEN THE Clean_Processor SHALL 修复损坏的 Unicode 字符

### Requirement 3: 通用分段模式

**User Story:** As a 知识库管理员, I want 使用通用分段模式处理文档, so that 文档被分割成独立的可检索块。

#### Acceptance Criteria

1. WHEN 使用通用分段模式 THEN THE Chunk_Processor SHALL 根据分段标识符（如 \n\n）分割文本
2. WHEN 分段超过最大长度 THEN THE Chunk_Processor SHALL 强制在最大长度处截断
3. WHEN 分段被创建 THEN THE Chunk_Processor SHALL 在相邻分段之间保留重叠内容（10-25%）
4. WHEN 分段完成 THEN THE Chunk_Processor SHALL 为每个分段生成唯一标识符

### Requirement 4: 父子分段模式

**User Story:** As a 知识库管理员, I want 使用父子分段模式处理文档, so that 检索时能同时获得精确匹配和完整上下文。

#### Acceptance Criteria

1. WHEN 使用父子分段模式 THEN THE Chunk_Processor SHALL 创建两层分段结构
2. WHEN 创建父分段 THEN THE Chunk_Processor SHALL 使用较大的文本单元（如段落或全文）
3. WHEN 创建子分段 THEN THE Chunk_Processor SHALL 从父分段中提取更小的单元（如句子）
4. WHEN 检索时 THEN THE Retrieval_Service SHALL 先搜索子分段，再返回对应的父分段作为上下文

### Requirement 5: 向量索引

**User Story:** As a 系统, I want 文档分段被转换为向量并存储, so that 可以进行语义搜索。

#### Acceptance Criteria

1. WHEN 分段准备好索引 THEN THE Vector_Service SHALL 使用 Embedding 模型将文本转换为向量
2. WHEN 向量生成成功 THEN THE Vector_Service SHALL 将向量存储到向量数据库（如 Qdrant）
3. WHEN 存储向量 THEN THE Vector_Service SHALL 同时存储分段的元数据（文档ID、标题、来源等）
4. WHEN 索引完成 THEN THE Vector_Service SHALL 更新知识库的向量计数

### Requirement 6: 进度追踪

**User Story:** As a 用户, I want 看到索引过程的详细进度, so that 我知道处理状态和预计完成时间。

#### Acceptance Criteria

1. WHEN 索引任务开始 THEN THE Progress_Tracker SHALL 记录任务开始时间
2. WHEN 任务进入新阶段 THEN THE Progress_Tracker SHALL 更新当前阶段状态（parsing, cleaning, splitting, indexing, completed）
3. WHEN 处理每个分段 THEN THE Progress_Tracker SHALL 更新已处理数量和百分比
4. WHEN 任务完成或失败 THEN THE Progress_Tracker SHALL 记录最终状态和统计信息

### Requirement 7: 检索管道

**User Story:** As a 用户, I want 能够搜索知识库内容, so that 我可以找到相关信息。

#### Acceptance Criteria

1. WHEN 用户提交查询 THEN THE Retrieval_Service SHALL 支持向量搜索、全文搜索或混合搜索
2. WHEN 执行向量搜索 THEN THE Retrieval_Service SHALL 计算查询向量与文档向量的相似度
3. WHEN 获取初始结果 THEN THE Retrieval_Service SHALL 根据 top_k 设置限制返回数量
4. IF 启用重排序 THEN THE Retrieval_Service SHALL 使用 Reranker 模型对结果重新排序

### Requirement 8: 关键词索引（可选）

**User Story:** As a 系统管理员, I want 支持关键词索引作为向量索引的补充, so that 可以进行基础的关键词搜索。

#### Acceptance Criteria

1. WHERE 启用关键词索引 THEN THE Keyword_Service SHALL 使用 TF-IDF 算法生成关键词索引
2. WHERE 启用关键词索引 THEN THE Keyword_Service SHALL 将索引存储在 Redis（缓存）和数据库（持久化）
3. WHEN 执行混合搜索 THEN THE Retrieval_Service SHALL 结合向量搜索和关键词搜索结果
