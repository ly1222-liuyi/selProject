# Requirements Document

## Introduction

知识库详情页面功能，用户点击知识库卡片后进入详情页面，支持文档管理、召回测试、设置等操作。页面顶部显示知识库信息和导航标签，下方显示对应内容区域。

## Glossary

- **Knowledge_Base_Detail_Page**: 知识库详情页面，显示单个知识库的完整信息和管理功能
- **Header_Section**: 顶部区域，包含返回按钮、知识库名称、导航标签
- **Document_List**: 文档列表组件，展示知识库中所有文档的表格视图
- **Recall_Test**: 召回测试功能，用于测试知识库的检索效果
- **Settings_Panel**: 设置面板，用于修改知识库配置
- **Navigation_Tabs**: 导航标签页，包含文档、召回测试、设置三个标签

## Requirements

### Requirement 1: 知识库详情页导航

**User Story:** 作为知识库管理员，我希望点击知识库卡片后进入详情页面，以便于查看和管理该知识库的所有内容。

#### Acceptance Criteria

1. WHEN 用户点击知识库卡片 THEN THE Router SHALL 导航到 `/knowledge/:id` 路由
2. WHEN 详情页加载完成 THEN THE Header_Section SHALL 在顶部显示返回按钮和知识库名称
3. WHEN 详情页加载完成 THEN THE Header_Section SHALL 显示知识库基本信息（描述、文档数量）
4. WHEN 详情页加载完成 THEN THE Navigation_Tabs SHALL 在顶部显示三个标签页（文档、召回测试、设置）
5. WHEN 用户点击返回按钮 THEN THE Router SHALL 导航回知识库列表页 `/knowledge`
6. IF 知识库ID不存在 THEN THE Knowledge_Base_Detail_Page SHALL 显示错误提示并提供返回列表的链接

### Requirement 2: 文档列表管理

**User Story:** 作为知识库管理员，我希望在详情页查看和管理知识库中的所有文档，以便于了解知识库内容并进行文档操作。

#### Acceptance Criteria

1. WHEN 文档标签页激活 THEN THE Document_List SHALL 显示文档表格，包含列：文档名称、字数、上传时间、状态、操作
2. WHEN 用户在搜索框输入关键词 THEN THE Document_List SHALL 过滤显示匹配的文档
3. WHEN 用户点击上传按钮或拖拽文件 THEN THE System SHALL 上传文件到当前知识库
4. WHEN 文档上传成功 THEN THE Document_List SHALL 刷新并显示新文档
5. WHEN 用户点击删除按钮 THEN THE System SHALL 显示确认对话框
6. WHEN 用户确认删除 THEN THE System SHALL 删除文档并刷新列表
7. WHEN 用户点击查看按钮 THEN THE System SHALL 显示文档详情对话框
8. WHEN 用户点击下载按钮 THEN THE System SHALL 下载文档文件
9. THE Document_List SHALL 在表格上方显示文档总数统计

### Requirement 3: 召回测试功能

**User Story:** 作为知识库管理员，我希望在详情页测试知识库的召回效果，以便于验证知识库检索质量。

#### Acceptance Criteria

1. WHEN 召回测试标签页激活 THEN THE Recall_Test SHALL 显示查询输入框和参数设置区域
2. WHEN 用户输入查询文本并点击测试按钮 THEN THE Recall_Test SHALL 调用检索API并显示结果
3. WHEN 召回结果返回 THEN THE Recall_Test SHALL 显示结果列表（文档片段、相关度分数、来源文档）
4. WHEN 召回结果返回 THEN THE Recall_Test SHALL 显示召回耗时
5. THE Recall_Test SHALL 提供 Top K 参数调整（1-20）
6. THE Recall_Test SHALL 提供分数阈值参数调整（0-1）
7. IF 查询文本为空 THEN THE Recall_Test SHALL 禁用测试按钮

### Requirement 4: 知识库设置

**User Story:** 作为知识库管理员，我希望在详情页修改知识库配置，以便于优化知识库的分段和检索效果。

#### Acceptance Criteria

1. WHEN 设置标签页激活 THEN THE Settings_Panel SHALL 显示知识库基本信息表单（名称、描述、颜色）
2. WHEN 设置标签页激活 THEN THE Settings_Panel SHALL 显示分段设置（分段模式、最大长度、重叠长度）
3. WHEN 设置标签页激活 THEN THE Settings_Panel SHALL 显示检索设置（检索模式、Top K、重排序开关）
4. WHEN 用户修改设置并点击保存 THEN THE System SHALL 调用更新API保存配置
5. WHEN 设置保存成功 THEN THE System SHALL 显示成功提示
6. IF 当前知识库为默认知识库 THEN THE Settings_Panel SHALL 隐藏删除按钮
7. WHEN 用户点击删除知识库按钮 THEN THE System SHALL 显示确认对话框
8. WHEN 用户确认删除知识库 THEN THE System SHALL 删除知识库并导航回列表页

### Requirement 5: 后端API支持

**User Story:** 作为系统开发者，我需要后端提供必要的API接口，以支持前端详情页的所有功能。

#### Acceptance Criteria

1. THE Backend SHALL 提供 `GET /api/knowledge-bases/{kb_id}/documents` 接口返回文档列表（支持分页和搜索）
2. THE Backend SHALL 提供 `DELETE /api/knowledge-bases/{kb_id}/documents/{doc_id}` 接口删除文档
3. THE Backend SHALL 提供 `POST /api/knowledge-bases/{kb_id}/recall-test` 接口执行召回测试
4. WHEN 召回测试API被调用 THEN THE Backend SHALL 返回匹配的文档片段、分数和耗时
5. THE Backend SHALL 在文档列表响应中包含字数统计字段
