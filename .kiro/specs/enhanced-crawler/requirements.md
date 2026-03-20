# Requirements Document

## Introduction

增强爬虫服务，使用多种爬虫策略（requests、Crawl4AI、Selenium/Playwright）来确保能完全爬取URL中的所有内容。当简单爬虫方法获取的链接较少时，自动切换到更强大的浏览器渲染方法。

## Glossary

- **Enhanced_Crawler**: 增强爬虫服务，整合多种爬虫策略
- **Simple_Strategy**: 基于requests + BeautifulSoup的简单爬虫策略
- **Crawl4AI_Strategy**: 基于Crawl4AI库的爬虫策略，支持部分JS渲染
- **Browser_Strategy**: 基于Selenium或Playwright的浏览器渲染爬虫策略
- **Link_Extractor**: 链接提取器，从HTML中提取所有有效链接
- **Strategy_Selector**: 策略选择器，根据页面特征选择最佳爬虫策略

## Requirements

### Requirement 1: 多策略爬虫架构

**User Story:** As a user, I want the crawler to use multiple strategies, so that I can extract all links from any type of webpage.

#### Acceptance Criteria

1. THE Enhanced_Crawler SHALL support at least three crawling strategies: Simple_Strategy, Crawl4AI_Strategy, and Browser_Strategy
2. WHEN a crawling request is received, THE Enhanced_Crawler SHALL attempt strategies in order of complexity (simple → advanced)
3. IF Simple_Strategy returns fewer than 5 links, THEN THE Enhanced_Crawler SHALL automatically try Crawl4AI_Strategy
4. IF Crawl4AI_Strategy returns fewer than 5 links, THEN THE Enhanced_Crawler SHALL automatically try Browser_Strategy
5. THE Enhanced_Crawler SHALL return the result from the strategy that extracts the most links

### Requirement 2: 简单爬虫策略（Simple Strategy）

**User Story:** As a user, I want a fast simple crawler for static pages, so that I can quickly extract content from simple websites.

#### Acceptance Criteria

1. THE Simple_Strategy SHALL use requests library with proper User-Agent headers
2. THE Simple_Strategy SHALL handle encoding detection automatically
3. THE Simple_Strategy SHALL extract links from all `<a>` tags with href attributes
4. THE Simple_Strategy SHALL also extract links from `<iframe>`, `<frame>`, and `<area>` tags
5. WHEN extracting links, THE Simple_Strategy SHALL convert relative URLs to absolute URLs
6. THE Simple_Strategy SHALL complete within 30 seconds timeout

### Requirement 3: Crawl4AI爬虫策略

**User Story:** As a user, I want a crawler that can handle some JavaScript rendering, so that I can extract content from semi-dynamic pages.

#### Acceptance Criteria

1. THE Crawl4AI_Strategy SHALL use the Crawl4AI library for page crawling
2. THE Crawl4AI_Strategy SHALL wait for page content to load before extracting
3. THE Crawl4AI_Strategy SHALL extract both static and dynamically loaded links
4. THE Crawl4AI_Strategy SHALL handle JavaScript-rendered content
5. WHEN Crawl4AI is not available, THE Enhanced_Crawler SHALL skip this strategy gracefully

### Requirement 4: 浏览器渲染爬虫策略（Browser Strategy）

**User Story:** As a user, I want a full browser-based crawler for complex JavaScript sites, so that I can extract all content from modern web applications.

#### Acceptance Criteria

1. THE Browser_Strategy SHALL use Playwright or Selenium for full browser rendering
2. THE Browser_Strategy SHALL wait for network idle state before extracting content
3. THE Browser_Strategy SHALL scroll the page to trigger lazy-loaded content
4. THE Browser_Strategy SHALL extract links after all JavaScript has executed
5. THE Browser_Strategy SHALL handle infinite scroll pages by scrolling multiple times
6. THE Browser_Strategy SHALL complete within 60 seconds timeout
7. IF browser is not available, THEN THE Enhanced_Crawler SHALL skip this strategy gracefully

### Requirement 5: 增强链接提取

**User Story:** As a user, I want comprehensive link extraction, so that I don't miss any links on the page.

#### Acceptance Criteria

1. THE Link_Extractor SHALL extract links from standard `<a href>` tags
2. THE Link_Extractor SHALL extract links from `onclick` JavaScript handlers
3. THE Link_Extractor SHALL extract links from `data-href` and `data-url` attributes
4. THE Link_Extractor SHALL extract links from inline JavaScript (window.location, href patterns)
5. THE Link_Extractor SHALL extract links from CSS `url()` patterns in style attributes
6. THE Link_Extractor SHALL filter out non-HTTP links (javascript:, mailto:, tel:, etc.)
7. THE Link_Extractor SHALL deduplicate extracted links
8. THE Link_Extractor SHALL only keep same-domain links by default

### Requirement 6: 预览功能增强

**User Story:** As a user, I want the preview to show all discovered links, so that I can see what will be crawled.

#### Acceptance Criteria

1. WHEN previewing a URL, THE Enhanced_Crawler SHALL use multi-strategy approach
2. THE preview response SHALL include the strategy used to extract links
3. THE preview response SHALL show total link count from each strategy attempted
4. THE preview response SHALL return all unique links (not limited to 20)
5. IF multiple strategies are tried, THE preview response SHALL indicate which strategy found the most links

### Requirement 7: 错误处理和回退

**User Story:** As a user, I want the crawler to handle errors gracefully, so that I always get the best possible result.

#### Acceptance Criteria

1. IF a strategy fails with an error, THEN THE Enhanced_Crawler SHALL try the next strategy
2. IF all strategies fail, THEN THE Enhanced_Crawler SHALL return an error with details
3. THE Enhanced_Crawler SHALL log which strategies were attempted and their results
4. WHEN a strategy times out, THE Enhanced_Crawler SHALL move to the next strategy
5. THE Enhanced_Crawler SHALL not crash if optional dependencies (Selenium, Playwright) are not installed
