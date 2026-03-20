# Implementation Plan: Enhanced Crawler

## Overview

实现多策略增强爬虫服务，整合requests、Crawl4AI和Playwright三种爬虫方法。

## Tasks

- [x] 1. 创建增强爬虫服务核心模块
  - [x] 1.1 创建 `app/services/enhanced_crawler.py` 文件
    - 定义 EnhancedCrawlerService 类
    - 定义 CrawlStrategy 抽象基类
    - 定义数据模型 (StrategyResult, CrawlResult, PreviewResult)
    - _Requirements: 1.1, 1.2_

  - [x] 1.2 实现 EnhancedLinkExtractor 类
    - 实现从 `<a>` 标签提取链接
    - 实现从 onclick 处理器提取链接
    - 实现从 data-href/data-url 属性提取链接
    - 实现从内联 JavaScript 提取链接
    - 实现从 iframe/frame/area 标签提取链接
    - 实现 URL 去重和过滤
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8_

- [x] 2. 实现三种爬虫策略
  - [x] 2.1 实现 SimpleStrategy
    - 使用 requests 库获取页面
    - 设置正确的 User-Agent
    - 自动检测编码
    - 30秒超时
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6_

  - [x] 2.2 实现 Crawl4AIStrategy
    - 使用 Crawl4AI 库爬取
    - 等待页面加载
    - 处理 JS 渲染内容
    - 优雅处理库不可用情况
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 2.3 实现 BrowserStrategy
    - 使用 Playwright 完整渲染
    - 等待网络空闲
    - 滚动页面触发懒加载
    - 60秒超时
    - 优雅处理浏览器不可用情况
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7_

- [x] 3. 实现策略协调和回退逻辑
  - [x] 3.1 实现策略选择和回退机制
    - 按复杂度顺序尝试策略
    - 链接数少于阈值时自动切换
    - 返回最佳结果
    - _Requirements: 1.2, 1.3, 1.4, 1.5_

  - [x] 3.2 实现错误处理和日志
    - 策略失败时继续下一个
    - 超时处理
    - 依赖缺失处理
    - 详细日志记录
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 4. 更新API端点
  - [x] 4.1 更新 preview-url 端点使用增强爬虫
    - 使用多策略方法
    - 返回所有链接（不限制20个）
    - 返回策略使用信息
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [x] 4.2 更新 crawl-url 端点使用增强爬虫
    - 集成增强爬虫服务
    - 保持向后兼容
    - _Requirements: 1.1_

- [x] 5. Checkpoint - 确保所有测试通过
  - 运行单元测试
  - 运行集成测试
  - 如有问题请询问用户

## Notes

- 优先实现核心功能，测试可选
- Crawl4AI 和 Playwright 作为可选依赖
- 保持与现有 SimpleCrawlerService 的兼容性
