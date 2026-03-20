# Implementation Plan: 知识库详情页面

## Overview

实现知识库详情页面，包含文档管理、召回测试、设置三个功能模块。采用顶部导航布局，前后端分离实现。

## Tasks

- [x] 1. 后端API实现
  - [x] 1.1 实现文档列表API
    - 添加 `GET /api/knowledge-bases/{kb_id}/documents` 端点
    - 支持分页参数 (page, page_size)
    - 支持关键词搜索 (keyword)
    - 返回文档列表和总数
    - _Requirements: 2.1, 2.2, 5.1, 5.5_

  - [x] 1.2 实现删除文档API
    - 添加 `DELETE /api/knowledge-bases/{kb_id}/documents/{doc_id}` 端点
    - 验证知识库和文档存在性
    - 删除文档记录
    - _Requirements: 2.5, 2.6, 5.2_

  - [x] 1.3 实现召回测试API
    - 添加 `POST /api/knowledge-bases/{kb_id}/recall-test` 端点
    - 接收查询参数 (query, top_k, score_threshold)
    - 调用检索服务获取结果
    - 返回结果列表和耗时
    - _Requirements: 3.2, 3.3, 3.4, 5.3, 5.4_

  - [ ]* 1.4 编写后端API属性测试
    - **Property 1: 文档搜索过滤正确性**
    - **Property 2: 文档删除一致性**
    - **Validates: Requirements 2.2, 2.6, 5.1, 5.2**

- [x] 2. 前端路由和页面框架
  - [x] 2.1 添加详情页路由
    - 在 router/index.ts 添加 `/knowledge/:id` 路由
    - 配置路由元信息
    - _Requirements: 1.1_

  - [x] 2.2 创建详情页组件框架
    - 创建 `frontend/src/views/knowledge/detail.vue`
    - 实现顶部导航区域（返回按钮、知识库名称、标签页）
    - 实现内容区域框架
    - _Requirements: 1.2, 1.3, 1.4, 1.5_

  - [x] 2.3 实现知识库卡片点击跳转
    - 修改 index.vue 中的卡片点击事件
    - 跳转到详情页
    - _Requirements: 1.1_

- [x] 3. 文档列表功能
  - [x] 3.1 实现文档列表表格
    - 显示文档名称、字数、上传时间、状态、操作列
    - 显示文档总数统计
    - _Requirements: 2.1, 2.9_

  - [x] 3.2 实现文档搜索功能
    - 添加搜索输入框
    - 实现关键词过滤
    - _Requirements: 2.2_

  - [x] 3.3 实现文档上传功能
    - 添加上传按钮和拖拽区域
    - 调用已有的上传API
    - 上传成功后刷新列表
    - _Requirements: 2.3, 2.4_

  - [x] 3.4 实现文档操作功能
    - 查看文档详情对话框
    - 下载文档
    - 删除文档（确认对话框）
    - _Requirements: 2.5, 2.6, 2.7, 2.8_

- [x] 4. 召回测试功能
  - [x] 4.1 实现召回测试界面
    - 查询输入框
    - 参数设置区域（Top K、分数阈值）
    - 测试按钮
    - _Requirements: 3.1, 3.5, 3.6, 3.7_

  - [x] 4.2 实现召回结果展示
    - 结果列表（文档片段、分数、来源）
    - 显示召回耗时
    - _Requirements: 3.2, 3.3, 3.4_

  - [ ]* 4.3 编写参数边界属性测试
    - **Property 3: 参数边界约束**
    - **Validates: Requirements 3.5, 3.6**

- [x] 5. 知识库设置功能
  - [x] 5.1 实现基本信息设置
    - 名称、描述、颜色编辑表单
    - _Requirements: 4.1_

  - [x] 5.2 实现分段设置
    - 分段模式、最大长度、重叠长度
    - _Requirements: 4.2_

  - [x] 5.3 实现检索设置
    - 检索模式、Top K、重排序开关
    - _Requirements: 4.3_

  - [x] 5.4 实现保存和删除功能
    - 保存按钮调用更新API
    - 删除按钮（默认知识库隐藏）
    - 确认对话框
    - _Requirements: 4.4, 4.5, 4.6, 4.7, 4.8_

  - [ ]* 5.5 编写设置保存属性测试
    - **Property 4: 设置保存 Round-Trip**
    - **Validates: Requirements 4.4**

- [x] 6. 错误处理和边界情况
  - [x] 6.1 实现错误页面
    - 知识库不存在时显示错误提示
    - 提供返回列表链接
    - _Requirements: 1.6_

  - [x] 6.2 实现API错误处理
    - 请求失败提示
    - 网络超时处理
    - _Requirements: 1.6_

- [x] 7. Checkpoint - 功能验证
  - 确保所有功能正常工作
  - 确保所有测试通过
  - 如有问题请告知

## Notes

- 任务标记 `*` 的为可选测试任务，可跳过以加快开发
- 后端API部分已有部分基础（上传、下载、详情），需要扩展
- 召回测试需要依赖向量检索服务
- 前端使用 Element Plus 组件库
