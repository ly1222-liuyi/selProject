# 需求文档

## 简介

校园知识问答Agent是一个智能问答系统，为高校师生提供校内政策咨询服务。系统通过爬虫技术构建统一的知识库平台，整合分散在各学院网站的政策信息，并结合智能检索和实时网络搜索能力，为用户提供准确、及时的答疑服务。

## 术语表

- **Knowledge_Base_Platform**: 知识库平台，存储从各学院网站爬取的政策信息的中心化数据库系统
- **Crawler_Service**: 爬虫服务，负责从指定网站抓取政策信息并存入知识库的组件
- **Query_Agent**: 查询Agent，处理用户问题并协调各检索渠道的核心组件
- **Retrieval_Engine**: 检索引擎，在知识库中搜索相关信息的组件
- **Web_Search_Service**: 网络搜索服务，当知识库无法满足查询时调用的外部搜索能力
- **Playwright_MCP**: 基于Playwright的MCP服务，用于AI自动化操作获取实时网页信息
- **Policy_Document**: 政策文档，从学院网站爬取的各类规章制度、通知公告等信息

## 需求

### 需求 1: 知识库平台构建

**用户故事:** 作为系统管理员，我希望能够通过爬虫自动采集各学院网站的政策信息并存储到知识库，以便为用户提供统一的信息源。

#### 验收标准

1. WHEN 管理员配置目标网站URL和爬取规则 THEN THE Crawler_Service SHALL 验证配置的有效性并保存爬取任务
2. WHEN 爬虫任务启动 THEN THE Crawler_Service SHALL 按照配置的规则抓取目标网站内容
3. WHEN 爬取到政策文档 THEN THE Crawler_Service SHALL 提取文档的标题、正文、发布时间、来源URL等元数据
4. WHEN 文档提取完成 THEN THE Crawler_Service SHALL 将文档及元数据存储到Knowledge_Base_Platform
5. WHEN 存储文档时遇到重复内容 THEN THE Crawler_Service SHALL 更新现有文档而非创建副本
6. WHEN 爬取过程中遇到网络错误或访问限制 THEN THE Crawler_Service SHALL 记录错误日志并支持重试机制

### 需求 2: 知识库检索能力

**用户故事:** 作为用户，我希望能够快速从知识库中检索到相关的政策信息，以便获得准确的答案。

#### 验收标准

1. WHEN 用户提交查询问题 THEN THE Retrieval_Engine SHALL 对问题进行语义理解和关键词提取
2. WHEN 检索知识库 THEN THE Retrieval_Engine SHALL 返回相关度最高的前N条政策文档
3. WHEN 返回检索结果 THEN THE Retrieval_Engine SHALL 包含文档标题、摘要、来源URL和相关度评分
4. WHEN 检索结果为空 THEN THE Retrieval_Engine SHALL 返回空结果标识以触发后续检索策略
5. WHEN 多个文档相关度相近 THEN THE Retrieval_Engine SHALL 按照发布时间优先返回最新文档

### 需求 3: 多层级检索策略

**用户故事:** 作为用户，我希望系统能够智能地选择最合适的信息源来回答我的问题，以便获得最准确和及时的答案。

#### 验收标准

1. WHEN 用户提交问题 THEN THE Query_Agent SHALL 首先调用Retrieval_Engine检索知识库
2. WHEN 知识库检索返回相关结果 THEN THE Query_Agent SHALL 基于检索结果生成答案并返回给用户
3. WHEN 知识库检索结果为空或相关度低于阈值 THEN THE Query_Agent SHALL 调用Web_Search_Service进行网络搜索
4. WHEN 网络搜索返回结果 THEN THE Query_Agent SHALL 整合搜索结果生成答案并返回给用户
5. WHERE 需要获取实时网页内容 WHEN 前两种方式都无法满足 THEN THE Query_Agent SHALL 调用Playwright_MCP执行自动化操作获取信息
6. WHEN 使用任何检索渠道获取信息 THEN THE Query_Agent SHALL 在答案中标注信息来源

### 需求 4: AI自动化网页操作

**用户故事:** 作为用户，当知识库和搜索引擎都无法提供答案时，我希望系统能够实时访问目标网站获取最新信息，以便解决复杂或动态的查询需求。

#### 验收标准

1. WHEN Query_Agent决定使用Playwright_MCP THEN THE Playwright_MCP SHALL 接收目标URL和操作指令
2. WHEN 执行网页操作 THEN THE Playwright_MCP SHALL 自动化浏览器访问目标网站
3. WHEN 在目标网站上操作 THEN THE Playwright_MCP SHALL 执行点击、输入、滚动等交互操作以获取信息
4. WHEN 提取到目标信息 THEN THE Playwright_MCP SHALL 返回结构化的内容数据
5. WHEN 操作过程对用户可见 THEN THE Query_Agent SHALL 实时向用户展示操作进度和中间步骤
6. IF 网页操作超时或失败 THEN THE Playwright_MCP SHALL 返回错误信息并终止操作

### 需求 5: 知识库更新与维护

**用户故事:** 作为系统管理员，我希望能够定期更新知识库内容并管理过期信息，以便保持知识库的时效性和准确性。

#### 验收标准

1. WHEN 管理员设置定时任务 THEN THE Crawler_Service SHALL 按照指定频率自动执行爬取任务
2. WHEN 检测到网站内容更新 THEN THE Crawler_Service SHALL 更新知识库中对应的文档
3. WHEN 文档超过设定的有效期 THEN THE Knowledge_Base_Platform SHALL 标记文档为过期状态
4. WHEN 检索过期文档 THEN THE Retrieval_Engine SHALL 降低其相关度权重或排除在结果之外
5. WHEN 管理员手动触发更新 THEN THE Crawler_Service SHALL 立即执行指定网站的爬取任务

### 需求 6: 用户交互与答案呈现

**用户故事:** 作为用户，我希望能够通过自然语言提问并获得清晰、结构化的答案，以便快速理解政策内容。

#### 验收标准

1. WHEN 用户输入问题 THEN THE Query_Agent SHALL 接受自然语言形式的查询
2. WHEN 生成答案 THEN THE Query_Agent SHALL 以结构化格式呈现答案内容
3. WHEN 答案来自知识库 THEN THE Query_Agent SHALL 显示原始文档的标题和链接
4. WHEN 答案来自网络搜索或Playwright操作 THEN THE Query_Agent SHALL 标注信息来源和获取时间
5. WHEN 使用Playwright_MCP获取信息 THEN THE Query_Agent SHALL 向用户展示操作过程的关键步骤
6. WHEN 无法找到相关答案 THEN THE Query_Agent SHALL 明确告知用户并建议其他查询方式

### 需求 7: 系统监控与日志

**用户故事:** 作为系统管理员，我希望能够监控系统运行状态和查看操作日志，以便及时发现和解决问题。

#### 验收标准

1. WHEN 爬虫任务执行 THEN THE Crawler_Service SHALL 记录爬取的URL数量、成功率和错误信息
2. WHEN 用户查询 THEN THE Query_Agent SHALL 记录查询内容、使用的检索渠道和响应时间
3. WHEN 系统组件发生错误 THEN THE Knowledge_Base_Platform SHALL 记录详细的错误堆栈和上下文信息
4. WHEN 管理员查看日志 THEN THE Knowledge_Base_Platform SHALL 提供日志查询和过滤功能
5. WHEN 系统性能指标异常 THEN THE Knowledge_Base_Platform SHALL 发送告警通知给管理员

### 需求 8: 知识库信息源分类管理

**用户故事:** 作为系统管理员和用户，我希望知识库中的信息能够按照来源类型进行分类管理，以便区分爬虫获得的校内信息和全网检索得到的外部信息。

#### 验收标准

1. WHEN 存储政策文档 THEN THE Knowledge_Base_Platform SHALL 标记文档的信息源类型（爬虫采集或网络搜索）
2. WHEN 爬虫服务存储文档 THEN THE Knowledge_Base_Platform SHALL 自动将文档标记为"爬虫采集"类型
3. WHEN 网络搜索结果被存储 THEN THE Knowledge_Base_Platform SHALL 自动将文档标记为"网络搜索"类型
4. WHEN 用户查看知识库 THEN THE Knowledge_Base_Platform SHALL 显示每个文档的信息源类型标签
5. WHEN 用户筛选知识库 THEN THE Knowledge_Base_Platform SHALL 支持按信息源类型过滤文档
6. WHEN 检索知识库 THEN THE Retrieval_Engine SHALL 在结果中包含信息源类型标识
7. WHEN 生成答案 THEN THE Query_Agent SHALL 在答案中明确标注信息来自爬虫采集还是网络搜索
