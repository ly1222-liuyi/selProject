# Requirements Document

## Introduction

爬虫管理模块用于配置和管理网页爬取任务，支持单页面爬取和递归爬取模式，提供定时任务调度、爬取深度控制、URL过滤等功能，帮助用户高效地采集和更新知识库内容。

## Glossary

- **Crawler_Manager**: 爬虫管理系统，负责爬虫任务的创建、配置、调度和监控
- **Crawl_Task**: 爬虫任务，包含目标URL、爬取规则、调度配置等信息
- **Crawl_Mode**: 爬取模式，分为单页面模式(single)和递归模式(recursive)
- **Crawl_Depth**: 爬取深度，递归爬取时从起始URL向下追踪链接的层数
- **URL_Filter**: URL过滤器，用于筛选要爬取或排除的URL模式
- **Schedule**: 定时调度，使用cron表达式定义任务执行时间
- **Crawl_Config**: 爬取配置，包含爬取模式、深度、数量限制等参数

## Requirements

### Requirement 1: 爬取模式配置

**User Story:** As a 管理员, I want 配置爬取模式（单页面/递归）, so that 我可以根据需求选择合适的爬取策略

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 提供单页面爬取模式，仅爬取指定URL的内容
2. THE Crawler_Manager SHALL 提供递归爬取模式，自动发现并爬取页面中的链接
3. WHEN 用户选择递归模式 THEN THE Crawler_Manager SHALL 显示深度和数量限制配置选项
4. WHEN 用户选择单页面模式 THEN THE Crawler_Manager SHALL 隐藏递归相关配置选项

### Requirement 2: 递归爬取深度控制

**User Story:** As a 管理员, I want 设置递归爬取的最大深度, so that 我可以控制爬取范围避免无限递归

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 允许设置最大爬取深度（1-10层）
2. WHEN 爬取深度达到设定值 THEN THE Crawler_Manager SHALL 停止继续追踪新链接
3. THE Crawler_Manager SHALL 默认设置爬取深度为3层
4. WHEN 深度设置为1 THEN THE Crawler_Manager SHALL 仅爬取起始页面及其直接链接

### Requirement 3: 最大URL数量限制

**User Story:** As a 管理员, I want 设置最大爬取URL数量, so that 我可以控制单次任务的爬取规模

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 允许设置最大爬取URL数量（1-1000）
2. WHEN 爬取URL数量达到设定值 THEN THE Crawler_Manager SHALL 停止爬取并保存已采集内容
3. THE Crawler_Manager SHALL 默认设置最大URL数量为50
4. THE Crawler_Manager SHALL 在任务执行时实时显示已爬取URL数量

### Requirement 4: 定时任务调度

**User Story:** As a 管理员, I want 设置定时爬取任务, so that 我可以自动定期更新知识库内容

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 支持设置定时任务执行周期
2. THE Crawler_Manager SHALL 提供预设周期选项：每小时、每天、每周、每月
3. THE Crawler_Manager SHALL 支持自定义cron表达式配置
4. WHEN 定时任务触发 THEN THE Crawler_Manager SHALL 自动执行爬取并记录执行日志
5. THE Crawler_Manager SHALL 显示下次执行时间

### Requirement 5: URL过滤规则

**User Story:** As a 管理员, I want 配置URL过滤规则, so that 我可以精确控制要爬取的页面范围

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 支持设置URL包含规则（白名单）
2. THE Crawler_Manager SHALL 支持设置URL排除规则（黑名单）
3. THE Crawler_Manager SHALL 支持通配符和正则表达式匹配
4. WHEN URL不符合过滤规则 THEN THE Crawler_Manager SHALL 跳过该URL
5. THE Crawler_Manager SHALL 默认排除静态资源URL（图片、CSS、JS等）

### Requirement 6: 爬虫任务创建

**User Story:** As a 管理员, I want 创建新的爬虫任务, so that 我可以添加新的数据源到知识库

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 提供任务创建表单，包含任务名称、目标URL、爬取配置
2. WHEN 用户提交创建表单 THEN THE Crawler_Manager SHALL 验证URL有效性
3. WHEN URL无效 THEN THE Crawler_Manager SHALL 显示错误提示
4. THE Crawler_Manager SHALL 支持任务创建后立即执行或仅保存

### Requirement 7: 爬虫任务编辑

**User Story:** As a 管理员, I want 编辑现有爬虫任务, so that 我可以调整爬取配置

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 允许编辑任务的所有配置项
2. WHEN 任务正在运行 THEN THE Crawler_Manager SHALL 禁止编辑并显示提示
3. THE Crawler_Manager SHALL 保存编辑历史记录

### Requirement 8: 爬虫任务状态管理

**User Story:** As a 管理员, I want 管理任务状态（启用/暂停/删除）, so that 我可以控制任务的执行

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 支持暂停活跃任务
2. THE Crawler_Manager SHALL 支持恢复暂停的任务
3. THE Crawler_Manager SHALL 支持删除任务（需二次确认）
4. WHEN 任务被暂停 THEN THE Crawler_Manager SHALL 跳过该任务的定时执行

### Requirement 9: 爬取执行监控

**User Story:** As a 管理员, I want 监控爬取任务执行状态, so that 我可以了解任务进度和结果

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 实时显示当前正在爬取的URL
2. THE Crawler_Manager SHALL 显示已爬取页面数、新建文档数、更新文档数
3. THE Crawler_Manager SHALL 显示爬取错误和跳过的URL
4. THE Crawler_Manager SHALL 支持手动停止正在执行的任务

### Requirement 10: 爬取历史记录

**User Story:** As a 管理员, I want 查看爬取历史记录, so that 我可以追踪任务执行情况

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 记录每次爬取的开始时间、结束时间、结果统计
2. THE Crawler_Manager SHALL 保存爬取过程中的错误日志
3. THE Crawler_Manager SHALL 支持按任务、时间范围筛选历史记录
4. THE Crawler_Manager SHALL 显示每次爬取采集的文档列表

### Requirement 11: 请求频率控制

**User Story:** As a 管理员, I want 设置请求频率限制, so that 我可以避免对目标网站造成过大压力

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 允许设置请求间隔时间（毫秒）
2. THE Crawler_Manager SHALL 默认设置请求间隔为1000毫秒
3. THE Crawler_Manager SHALL 支持设置并发请求数（1-10）
4. WHEN 请求间隔过短 THEN THE Crawler_Manager SHALL 显示警告提示

### Requirement 12: 全局默认配置

**User Story:** As a 管理员, I want 设置全局默认爬取配置, so that 新建任务时可以使用默认值

#### Acceptance Criteria

1. THE Crawler_Manager SHALL 提供全局配置页面
2. THE Crawler_Manager SHALL 允许设置默认爬取模式、深度、数量限制
3. THE Crawler_Manager SHALL 允许设置默认请求频率
4. WHEN 创建新任务 THEN THE Crawler_Manager SHALL 自动填充全局默认配置
