# 需求文档

## 简介

知识库检索设置统一功能，确保知识库管理中的"设置"页面的检索设置与召回测试中的检索设置面板在 UI 和后端逻辑上保持完全一致。

## 术语表

- **Knowledge_Base_Settings**: 知识库设置页面，用于配置知识库的基本信息和检索参数
- **Recall_Test_Settings**: 召回测试中的检索设置面板，用于配置召回测试的检索参数
- **Retrieval_Settings**: 检索设置，包含检索模式、Rerank模型、Top K、Score阈值等参数
- **Retrieval_Mode**: 检索模式，包括向量检索(vector)、全文检索(fulltext)、混合检索(hybrid)

## 需求

### 需求 1: 检索设置 UI 统一

**用户故事:** 作为系统管理员，我希望知识库设置中的检索设置与召回测试的检索设置面板保持一致的 UI 风格和交互方式，以便获得一致的用户体验。

#### 验收标准

1. WHEN 用户查看知识库设置页面的检索设置 THEN THE Knowledge_Base_Settings SHALL 显示与召回测试相同的三种检索模式卡片（向量检索、全文检索、混合检索）
2. WHEN 用户选择向量检索模式 THEN THE Knowledge_Base_Settings SHALL 显示 Rerank 模型开关、模型选择器、Top K 参数和 Score 阈值参数
3. WHEN 用户选择全文检索模式 THEN THE Knowledge_Base_Settings SHALL 显示与向量检索相同的参数设置界面
4. WHEN 用户选择混合检索模式 THEN THE Knowledge_Base_Settings SHALL 显示权重设置和 Rerank 模型两种子模式选择
5. WHEN 用户选择混合检索的权重设置模式 THEN THE Knowledge_Base_Settings SHALL 显示语义/关键词权重滑块
6. WHEN 用户选择混合检索的 Rerank 模式 THEN THE Knowledge_Base_Settings SHALL 显示 Rerank 模型选择器

### 需求 2: 检索设置参数统一

**用户故事:** 作为系统管理员，我希望知识库设置中保存的检索参数能够被召回测试正确读取和使用，以便召回测试使用知识库的默认检索配置。

#### 验收标准

1. WHEN 用户保存知识库检索设置 THEN THE Knowledge_Base_Settings SHALL 保存所有检索参数到数据库
2. WHEN 用户打开召回测试 THEN THE Recall_Test_Settings SHALL 从知识库设置中读取默认检索参数
3. WHEN 用户在召回测试中修改检索参数 THEN THE Recall_Test_Settings SHALL 仅用于当前测试，不影响知识库设置
4. WHEN 用户执行召回测试 THEN THE Retrieval_Engine SHALL 使用召回测试面板中的参数进行检索

### 需求 3: 后端检索逻辑统一

**用户故事:** 作为开发者，我希望知识库设置和召回测试使用相同的后端检索逻辑，以便确保检索结果的一致性。

#### 验收标准

1. WHEN 后端接收检索请求 THEN THE Retrieval_Engine SHALL 根据 retrieval_mode 参数选择对应的检索策略
2. WHEN retrieval_mode 为 vector THEN THE Retrieval_Engine SHALL 执行向量检索并可选应用 Rerank
3. WHEN retrieval_mode 为 fulltext THEN THE Retrieval_Engine SHALL 执行全文检索并可选应用 Rerank
4. WHEN retrieval_mode 为 hybrid THEN THE Retrieval_Engine SHALL 根据 hybrid_mode 执行权重融合或 Rerank 重排序
5. WHEN enable_score_threshold 为 true THEN THE Retrieval_Engine SHALL 过滤低于 score_threshold 的结果

