# Implementation Plan: 爬虫管理模块

## Overview

本实现计划将爬虫管理模块分为数据库迁移、后端API、前端界面三个主要部分，按照依赖关系逐步实现。

## Tasks

- [x] 1. 数据库模型扩展
  - [x] 1.1 扩展CrawlerTask模型，添加爬取配置字段
    - 添加crawl_mode、max_depth、max_pages字段
    - 添加url_include_patterns、url_exclude_patterns字段
    - 添加request_interval、concurrent_requests字段
    - 添加schedule_preset字段
    - _Requirements: 1.1, 1.2, 2.1, 3.1, 4.1, 5.1, 5.2, 11.1, 11.3_
  
  - [x] 1.2 创建CrawlHistory模型
    - 创建爬取历史表，包含执行信息和统计数据
    - 添加crawled_urls、error_logs、skipped_urls JSON字段
    - _Requirements: 10.1, 10.2, 10.3, 10.4_
  
  - [x] 1.3 创建CrawlerConfig模型
    - 创建全局配置表
    - _Requirements: 12.1, 12.2, 12.3_
  
  - [x] 1.4 创建数据库迁移脚本
    - 使用Alembic创建迁移
    - _Requirements: 1.1, 10.1, 12.1_

- [x] 2. 后端服务层实现
  - [x] 2.1 实现URL过滤服务
    - 实现URLFilterService类
    - 支持通配符和正则表达式匹配
    - 实现默认静态资源排除
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [x] 2.2 编写URL过滤属性测试
    - **Property 5: URL过滤规则正确性**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**
  
  - [x] 2.3 实现定时调度服务
    - 实现SchedulerService类
    - 支持预设周期转换为cron表达式
    - 实现下次执行时间计算
    - _Requirements: 4.1, 4.2, 4.3, 4.5_
  
  - [x] 2.4 编写Cron解析属性测试
    - **Property 4: Cron表达式解析正确性**
    - **Validates: Requirements 4.2, 4.3, 4.5**

- [x] 3. Checkpoint - 确保服务层测试通过
  - 运行所有测试，确保服务层功能正确
  - 如有问题请询问用户

- [x] 4. 后端API实现
  - [x] 4.1 实现任务CRUD API
    - POST /api/crawler/tasks - 创建任务
    - GET /api/crawler/tasks - 获取任务列表
    - GET /api/crawler/tasks/{id} - 获取任务详情
    - PUT /api/crawler/tasks/{id} - 更新任务
    - DELETE /api/crawler/tasks/{id} - 删除任务
    - _Requirements: 6.1, 6.2, 7.1, 8.3_
  
  - [x] 4.2 实现任务状态管理API
    - PATCH /api/crawler/tasks/{id}/status - 更新状态
    - POST /api/crawler/tasks/{id}/trigger - 手动触发
    - POST /api/crawler/tasks/{id}/stop - 停止执行
    - _Requirements: 8.1, 8.2, 9.4_
  
  - [x] 4.3 实现全局配置API
    - GET /api/crawler/config - 获取配置
    - PUT /api/crawler/config - 更新配置
    - _Requirements: 12.1, 12.2, 12.3, 12.4_
  
  - [x] 4.4 实现历史记录API
    - GET /api/crawler/history - 获取历史列表
    - GET /api/crawler/history/{id} - 获取历史详情
    - GET /api/crawler/history/{id}/documents - 获取采集文档
    - _Requirements: 10.1, 10.2, 10.3, 10.4_
  
  - [x] 4.5 编写配置边界值属性测试
    - **Property 9: 配置边界值验证**
    - **Validates: Requirements 2.1, 3.1, 11.1, 11.3**

- [x] 5. 集成爬虫服务
  - [x] 5.1 修改SimpleCrawlerService支持新配置
    - 支持crawl_mode参数
    - 支持URL过滤规则
    - 支持请求间隔和并发控制
    - _Requirements: 1.1, 1.2, 5.4, 11.1, 11.3_
  
  - [x] 5.2 实现爬取历史记录
    - 爬取开始时创建历史记录
    - 爬取过程中更新统计数据
    - 爬取结束时保存完整日志
    - _Requirements: 10.1, 10.2_
  
  - [x] 5.3 编写爬取模式属性测试
    - **Property 1: 爬取模式行为正确性**
    - **Validates: Requirements 1.1, 1.2**
  
  - [x] 5.4 编写深度限制属性测试
    - **Property 2: 深度限制有效性**
    - **Validates: Requirements 2.1, 2.2**
  
  - [x] 5.5 编写数量限制属性测试
    - **Property 3: 数量限制有效性**
    - **Validates: Requirements 3.1, 3.2**

- [x] 6. Checkpoint - 确保后端API测试通过
  - 运行所有测试，确保API功能正确
  - 如有问题请询问用户

- [x] 7. 前端API层
  - [x] 7.1 扩展crawler.ts API定义
    - 添加任务CRUD接口
    - 添加配置接口
    - 添加历史记录接口
    - _Requirements: 6.1, 7.1, 10.1, 12.1_

- [x] 8. 前端任务列表页面
  - [x] 8.1 重构任务列表表格
    - 显示爬取模式、执行周期、下次执行时间
    - 添加状态切换按钮
    - 添加编辑、删除操作
    - _Requirements: 8.1, 8.2, 8.3_
  
  - [x] 8.2 实现任务创建对话框
    - 基本信息表单
    - 爬取模式选择
    - 递归配置（深度、数量）
    - _Requirements: 1.3, 1.4, 6.1_
  
  - [x] 8.3 实现定时配置
    - 预设周期选择
    - 自定义cron表达式输入
    - 下次执行时间显示
    - _Requirements: 4.1, 4.2, 4.3, 4.5_
  
  - [x] 8.4 实现URL过滤配置
    - 白名单输入
    - 黑名单输入
    - _Requirements: 5.1, 5.2_
  
  - [x] 8.5 实现请求控制配置
    - 请求间隔设置
    - 并发数设置
    - _Requirements: 11.1, 11.3, 11.4_

- [x] 9. 前端任务编辑和详情
  - [x] 9.1 实现任务编辑对话框
    - 复用创建表单
    - 运行中禁止编辑
    - _Requirements: 7.1, 7.2_
  
  - [x] 9.2 实现任务详情对话框
    - 显示完整配置信息
    - 显示执行统计
    - _Requirements: 9.2, 9.3_

- [x] 10. 前端历史记录页面
  - [x] 10.1 实现历史记录列表
    - 按任务、时间筛选
    - 显示执行统计
    - _Requirements: 10.1, 10.3_
  
  - [x] 10.2 实现历史详情对话框
    - 显示爬取的URL列表
    - 显示错误日志
    - 显示采集的文档
    - _Requirements: 10.2, 10.4_

- [x] 11. 前端全局配置页面
  - [x] 11.1 实现全局配置表单
    - 默认爬取模式
    - 默认深度和数量
    - 默认请求频率
    - 默认排除规则
    - _Requirements: 12.1, 12.2, 12.3_

- [x] 12. Final Checkpoint - 完整功能测试
  - 确保所有测试通过
  - 验证前后端集成
  - 如有问题请询问用户

## Notes

- 所有任务都是必须完成的
- 每个任务引用具体的需求编号以便追踪
- Checkpoint任务用于阶段性验证
- 属性测试验证核心正确性属性
