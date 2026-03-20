# Implementation Plan: Dify RAG Implementation

## Overview

本实现计划参考 Dify 的 RAG 引擎，将其核心功能应用到我们的知识库系统中。主要包括 ETL 索引管道、文本清洗、分段处理和向量索引。

## Tasks

- [x] 1. 创建清洗处理器模块
  - 创建 `app/services/clean_processor.py`
  - 实现 CleanConfig 和 CleanProcessor 类
  - 支持移除空白、URL、邮箱、特殊字符
  - 支持修复 Unicode 问题
  - _Requirements: 2.1, 2.2, 2.3, 2.4_

- [x] 2. 创建分段处理器模块
  - 创建 `app/services/chunk_processor.py`
  - 实现 Chunk、ChunkConfig、ParentChildConfig 数据类
  - 实现 ChunkProcessor 类
  - [ ] 2.1 实现通用分段模式 (chunk_general)
    - 按分段标识符分割
    - 按最大长度二次分割
    - 保留重叠内容
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  - [ ] 2.2 实现父子分段模式 (chunk_parent_child)
    - 创建父分段（段落/全文）
    - 创建子分段（句子）
    - 建立父子关系
    - _Requirements: 4.1, 4.2, 4.3_

- [x] 3. 更新索引任务使用知识库分段设置
  - 修改 `app/tasks/indexing_tasks.py`
  - 从知识库读取分段配置
  - 使用与预览一致的分段逻辑
  - _Requirements: 3.1, 3.2, 3.3_

- [x] 4. 更新文档分段 API
  - 修改 `app/api/document.py` 的 `/segment` 端点
  - 修复预处理逻辑（先分割再清洗）
  - 确保与向量化分段逻辑一致
  - _Requirements: 3.1, 3.2_

- [x] 5. 优化前端进度动画
  - 修改 `frontend/src/views/knowledge/index.vue`
  - 检测进度跳跃并平滑过渡
  - 提高动画更新频率
  - _Requirements: 6.3_

- [x] 6. 集成清洗和分段处理器到索引任务
  - [x] 6.1 在索引任务中使用 CleanProcessor
  - [x] 6.2 在索引任务中使用 ChunkProcessor
  - [x] 6.3 支持父子分段模式
  - _Requirements: 1.2, 1.3, 4.1, 4.2, 4.3_

- [x] 7. Checkpoint - 验证基础功能
  - [x] 测试文档上传和向量化
  - [x] 验证分段数量与预览一致（1个文档 -> 5个分段）
  - [x] 验证向量计数正确更新（vectorCount = 5）
  - [x] 验证进度条平滑显示（100%完成）

- [ ]* 8. 添加属性测试
  - [ ]* 8.1 分段完整性属性测试
    - **Property 1: 分段完整性**
    - **Validates: Requirements 3.1, 3.2**
  - [ ]* 8.2 分段长度约束属性测试
    - **Property 2: 分段长度约束**
    - **Validates: Requirements 3.2**
  - [ ]* 8.3 重叠一致性属性测试
    - **Property 3: 重叠一致性**
    - **Validates: Requirements 3.3**

- [ ] 9. 实现检索管道优化
  - [ ] 9.1 支持混合搜索（向量+关键词）
  - [ ] 9.2 实现 Reranking 功能
  - [ ] 9.3 支持父子模式检索
  - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [ ] 10. Final checkpoint - 完整功能验证
  - 端到端测试完整流程
  - 验证所有分段模式
  - 验证检索质量

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- 已完成的任务标记为 [x]
