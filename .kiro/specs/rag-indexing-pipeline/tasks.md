# Implementation Plan: RAG Indexing Pipeline

## Overview

本实现计划将 RAG 文档索引管道分解为可执行的编码任务，参考 Dify 和 RAGFlow 的实现方式，使用 Celery 任务队列实现可靠的异步处理，并提供详细的多阶段进度反馈。

## Tasks

- [-] 1. 创建进度追踪器和数据模型
  - [x] 1.1 创建 IndexingStage 枚举和 ProgressStatus 数据模型
    - 在 `app/schemas/indexing.py` 中定义状态枚举和进度模型
    - 包含所有必要字段：task_id, status, progress, timing, error
    - _Requirements: 2.1, 3.1_
  
  - [x] 1.2 实现 ProgressTracker 类
    - 在 `app/services/progress_tracker.py` 中实现
    - 使用 Redis 存储状态，支持 TTL 过期
    - 实现 update_stage, update_progress, set_error, get_status 方法
    - _Requirements: 2.2, 2.3, 2.4, 7.1_
  
  - [ ] 1.3 编写 ProgressTracker 属性测试
    - **Property 10: Status Persistence Round Trip**
    - **Validates: Requirements 7.1**

- [ ] 2. 实现文档处理器
  - [ ] 2.1 创建 DocumentProcessor 类
    - 在 `app/services/document_processor.py` 中实现
    - 整合现有的 document_parser.py 功能
    - 实现 parse, clean, split 方法
    - _Requirements: 4.1, 4.2, 4.3, 4.4_
  
  - [ ] 2.2 编写分段属性测试
    - **Property 5: Chunk Token Count Within Limit**
    - **Property 6: Adjacent Chunks Have Overlap**
    - **Property 7: Chunk Contains Required Metadata**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

- [ ] 3. Checkpoint - 确保基础组件测试通过
  - 运行所有属性测试，确保通过
  - 如有问题请询问用户

- [-] 4. 创建 Celery 索引任务
  - [x] 4.1 创建 indexing_task Celery 任务
    - 在 `app/tasks/indexing_tasks.py` 中实现
    - 实现完整的处理流程：parsing → cleaning → splitting → indexing
    - 在每个阶段更新 ProgressTracker
    - 支持重试机制 (max_retries=3)
    - _Requirements: 1.1, 1.4, 2.1, 2.2_
  
  - [x] 4.2 实现批量向量化逻辑
    - 集成现有的 VectorizationService
    - 支持批量处理 (batch_size=32)
    - 失败时降级为单个处理
    - _Requirements: 5.1, 5.2_
  
  - [x] 4.3 实现错误处理和部分失败逻辑
    - 单个文档失败时继续处理其他文档
    - 记录失败详情到 ProgressTracker
    - _Requirements: 6.1, 6.4_

- [ ] 5. 创建 API 端点
  - [ ] 5.1 实现启动索引任务 API
    - POST `/api/knowledge-bases/{kb_id}/indexing/start`
    - 提交 Celery 任务并返回 task_id
    - Celery 不可用时回退到同步处理
    - _Requirements: 1.1, 1.2, 1.3_
  
  - [ ] 5.2 实现获取任务状态 API
    - GET `/api/knowledge-bases/{kb_id}/indexing/status/{task_id}`
    - 从 ProgressTracker 读取状态
    - _Requirements: 3.1_
  
  - [ ] 5.3 实现重试和取消 API
    - POST `/api/knowledge-bases/{kb_id}/indexing/retry/{task_id}`
    - POST `/api/knowledge-bases/{kb_id}/indexing/cancel/{task_id}`
    - _Requirements: 6.3_
  
  - [ ] 5.4 编写 API 属性测试
    - **Property 1: Task Submission Returns Valid ID**
    - **Property 2: Status Values Are Valid**
    - **Property 3: Status Contains Required Fields**
    - **Property 4: Failed Status Contains Error Info**
    - **Validates: Requirements 1.1, 1.2, 2.1, 2.2, 2.3, 2.4, 3.1, 6.1**

- [ ] 6. Checkpoint - 确保后端功能完整
  - 运行所有测试，确保通过
  - 手动测试 API 端点
  - 如有问题请询问用户

- [ ] 7. 更新前端进度显示
  - [x] 7.1 更新 knowledgeBase.ts API 定义
    - 添加新的 API 接口类型定义
    - 更新 VectorizeStatusResponse 类型
    - _Requirements: 3.1_
  
  - [x] 7.2 更新知识库页面进度显示
    - 修改 `frontend/src/views/knowledge/index.vue`
    - 显示当前阶段和阶段描述
    - 显示详细进度信息（已处理/总数）
    - 显示预估剩余时间
    - _Requirements: 3.4_
  
  - [ ] 7.3 添加错误显示和重试功能
    - 失败时显示错误原因和失败阶段
    - 添加重试按钮
    - _Requirements: 6.2, 6.3_

- [x] 8. 兼容性处理
  - [x] 8.1 保持现有 API 兼容
    - 保留 `/vectorize/start` 和 `/vectorize/status` 端点
    - 内部调用新的索引任务
    - _Requirements: 向后兼容_
  
  - [x] 8.2 更新现有向量化调用
    - 修改 `app/api/knowledge_base.py` 中的 start_vectorize_knowledge_base
    - 使用新的 Celery 任务替代 asyncio.create_task
    - _Requirements: 1.1_

- [ ] 9. Final Checkpoint - 完整功能验证
  - 运行所有测试
  - 端到端测试：创建知识库 → 上传文档 → 向量化 → 验证进度显示
  - 确保所有测试通过，如有问题请询问用户

## Notes

- All tasks are required for comprehensive implementation
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
