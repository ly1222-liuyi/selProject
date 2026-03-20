# Requirements Document

## Introduction

本文档定义了 RAG 文档索引管道的需求，参考 Dify 和 RAGFlow 的实现方式，解决当前嵌入处理一直转圈没进度的问题。核心目标是实现一个可靠的、有进度反馈的文档向量化处理流程。

## Glossary

- **Indexing_Pipeline**: 文档索引管道，负责将文档从原始格式转换为可检索的向量格式
- **Document_Processor**: 文档处理器，负责解析、清洗、分段文档
- **Embedding_Service**: 嵌入服务，负责将文本转换为向量
- **Task_Queue**: 任务队列，使用 Celery 管理异步任务
- **Progress_Tracker**: 进度追踪器，记录和报告处理进度
- **Chunk**: 文档分段，将长文档切分成的小段文本

## Requirements

### Requirement 1: 异步任务队列处理

**User Story:** As a 用户, I want 文档向量化任务在后台可靠执行, so that 即使关闭浏览器任务也能继续处理。

#### Acceptance Criteria

1. WHEN 用户启动向量化任务 THEN THE Indexing_Pipeline SHALL 将任务提交到 Celery 任务队列
2. WHEN 任务提交成功 THEN THE Task_Queue SHALL 返回任务ID供后续查询
3. WHEN Celery Worker 不可用 THEN THE Indexing_Pipeline SHALL 回退到同步处理模式并提示用户
4. THE Task_Queue SHALL 支持任务重试机制，失败后最多重试3次

### Requirement 2: 多阶段处理流程

**User Story:** As a 用户, I want 看到文档处理的详细阶段, so that 我能了解当前处理进度。

#### Acceptance Criteria

1. THE Indexing_Pipeline SHALL 将处理分为以下阶段：waiting（等待）、parsing（解析）、cleaning（清洗）、splitting（分段）、indexing（索引）、completed（完成）、failed（失败）
2. WHEN 进入每个阶段 THEN THE Progress_Tracker SHALL 更新状态并记录时间戳
3. WHEN 处理完成 THEN THE Progress_Tracker SHALL 记录总耗时和各阶段耗时
4. IF 任何阶段失败 THEN THE Progress_Tracker SHALL 记录错误信息和失败阶段

### Requirement 3: 实时进度反馈

**User Story:** As a 用户, I want 实时看到处理进度百分比, so that 我能预估剩余时间。

#### Acceptance Criteria

1. THE Progress_Tracker SHALL 提供以下信息：当前阶段、已处理数量、总数量、进度百分比、预估剩余时间
2. WHEN 处理分段时 THEN THE Progress_Tracker SHALL 每处理10个分段更新一次进度
3. THE Frontend SHALL 每2秒轮询一次进度状态
4. WHEN 进度更新 THEN THE Frontend SHALL 显示进度条和当前阶段描述

### Requirement 4: 文档分段处理

**User Story:** As a 用户, I want 文档被智能分段, so that 检索结果更精确。

#### Acceptance Criteria

1. THE Document_Processor SHALL 支持按token数量分段（默认500 tokens）
2. THE Document_Processor SHALL 支持分段重叠（默认50 tokens）
3. WHEN 分段完成 THEN THE Document_Processor SHALL 返回分段列表和统计信息
4. THE Document_Processor SHALL 保留分段的元数据（标题、位置索引、所属文档ID）

### Requirement 5: 批量向量化

**User Story:** As a 用户, I want 分段批量向量化, so that 处理效率更高。

#### Acceptance Criteria

1. THE Embedding_Service SHALL 支持批量处理（默认每批32个分段）
2. WHEN 批量请求失败 THEN THE Embedding_Service SHALL 自动降级为单个处理
3. THE Embedding_Service SHALL 在每批处理后更新进度
4. IF Embedding服务不可用 THEN THE Embedding_Service SHALL 返回明确错误信息

### Requirement 6: 错误处理和恢复

**User Story:** As a 用户, I want 处理失败时能看到错误原因并重试, so that 我能解决问题。

#### Acceptance Criteria

1. IF 处理失败 THEN THE Indexing_Pipeline SHALL 记录详细错误信息
2. WHEN 用户查看失败任务 THEN THE Frontend SHALL 显示错误原因和失败阶段
3. THE Frontend SHALL 提供重试按钮允许用户重新启动失败的任务
4. WHEN 部分文档处理失败 THEN THE Indexing_Pipeline SHALL 继续处理其他文档并汇总结果

### Requirement 7: 状态持久化

**User Story:** As a 用户, I want 处理状态被持久化, so that 刷新页面后仍能看到进度。

#### Acceptance Criteria

1. THE Progress_Tracker SHALL 将状态存储到 Redis 或数据库
2. WHEN 用户刷新页面 THEN THE Frontend SHALL 恢复显示当前处理状态
3. THE Progress_Tracker SHALL 保留最近24小时的任务状态记录
4. WHEN 任务完成超过24小时 THEN THE Progress_Tracker SHALL 自动清理状态记录
