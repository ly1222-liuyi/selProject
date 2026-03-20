# Design Document: Enhanced Crawler

## Overview

增强爬虫服务采用多策略架构，整合三种爬虫方法（requests、Crawl4AI、Playwright）来确保能完全爬取URL中的所有内容。系统会自动根据页面特征和提取结果选择最佳策略。

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    EnhancedCrawlerService                    │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Simple    │  │  Crawl4AI   │  │      Browser        │  │
│  │  Strategy   │  │  Strategy   │  │     Strategy        │  │
│  │ (requests)  │  │             │  │ (Playwright/Selenium)│  │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘  │
│         │                │                     │             │
│         └────────────────┼─────────────────────┘             │
│                          │                                   │
│                  ┌───────▼───────┐                          │
│                  │ LinkExtractor │                          │
│                  │  (Enhanced)   │                          │
│                  └───────────────┘                          │
└─────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. EnhancedCrawlerService

主服务类，协调多种爬虫策略。

```python
class EnhancedCrawlerService:
    """增强爬虫服务 - 多策略爬虫"""
    
    def __init__(self, min_links_threshold: int = 5):
        self.min_links_threshold = min_links_threshold
        self.link_extractor = EnhancedLinkExtractor()
    
    async def crawl_page(self, url: str) -> CrawlResult:
        """使用多策略爬取页面"""
        pass
    
    async def preview_url(self, url: str) -> PreviewResult:
        """预览URL，返回所有发现的链接"""
        pass
```

### 2. CrawlStrategy (Abstract Base)

```python
class CrawlStrategy(ABC):
    """爬虫策略基类"""
    
    @abstractmethod
    async def crawl(self, url: str) -> StrategyResult:
        """执行爬取"""
        pass
    
    @property
    @abstractmethod
    def name(self) -> str:
        """策略名称"""
        pass
```

### 3. SimpleStrategy

```python
class SimpleStrategy(CrawlStrategy):
    """简单爬虫策略 - requests + BeautifulSoup"""
    
    async def crawl(self, url: str) -> StrategyResult:
        # 使用requests获取页面
        # 使用BeautifulSoup解析
        pass
```

### 4. Crawl4AIStrategy

```python
class Crawl4AIStrategy(CrawlStrategy):
    """Crawl4AI爬虫策略"""
    
    async def crawl(self, url: str) -> StrategyResult:
        # 使用Crawl4AI库爬取
        # 支持部分JS渲染
        pass
```

### 5. BrowserStrategy

```python
class BrowserStrategy(CrawlStrategy):
    """浏览器渲染爬虫策略 - Playwright"""
    
    async def crawl(self, url: str) -> StrategyResult:
        # 使用Playwright完整渲染页面
        # 滚动页面触发懒加载
        # 等待网络空闲
        pass
```

### 6. EnhancedLinkExtractor

```python
class EnhancedLinkExtractor:
    """增强链接提取器"""
    
    def extract_links(self, html: str, base_url: str) -> List[str]:
        """从HTML中提取所有链接"""
        links = []
        links.extend(self._extract_from_a_tags(html, base_url))
        links.extend(self._extract_from_onclick(html, base_url))
        links.extend(self._extract_from_data_attrs(html, base_url))
        links.extend(self._extract_from_inline_js(html, base_url))
        links.extend(self._extract_from_iframes(html, base_url))
        return self._deduplicate_and_filter(links, base_url)
```

## Data Models

```python
@dataclass
class StrategyResult:
    """策略执行结果"""
    success: bool
    html: str
    content: str
    links: List[str]
    strategy_name: str
    error: Optional[str] = None
    execution_time: float = 0.0

@dataclass
class CrawlResult:
    """爬取结果"""
    success: bool
    url: str
    title: str
    content: str
    html: str
    links: List[str]
    strategy_used: str
    strategies_tried: List[str]
    link_counts: Dict[str, int]  # 每个策略发现的链接数

@dataclass
class PreviewResult:
    """预览结果"""
    success: bool
    url: str
    title: str
    content_preview: str
    content_length: int
    links: List[LinkInfo]
    total_links: int
    strategy_used: str
    strategies_tried: List[str]
    link_counts: Dict[str, int]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Strategy Fallback on Low Link Count

*For any* URL crawl request where the current strategy returns fewer than the threshold number of links, the Enhanced_Crawler SHALL automatically try the next more advanced strategy.

**Validates: Requirements 1.3, 1.4**

### Property 2: Best Result Selection

*For any* URL crawl request where multiple strategies are tried, the Enhanced_Crawler SHALL return the result from the strategy that extracted the most links.

**Validates: Requirements 1.5**

### Property 3: Comprehensive Link Extraction

*For any* HTML content containing links in `<a>` tags, onclick handlers, data-href attributes, or inline JavaScript, the Link_Extractor SHALL extract all valid HTTP/HTTPS links.

**Validates: Requirements 5.1, 5.2, 5.3, 5.4**

### Property 4: Link Filtering and Deduplication

*For any* set of extracted links, the Link_Extractor SHALL return only unique, same-domain HTTP/HTTPS links with no duplicates.

**Validates: Requirements 5.6, 5.7, 5.8**

### Property 5: Relative URL Conversion

*For any* relative URL found in HTML, the Link_Extractor SHALL convert it to an absolute URL using the base URL.

**Validates: Requirements 2.5**

### Property 6: Graceful Error Handling

*For any* strategy that fails or times out, the Enhanced_Crawler SHALL continue to the next strategy without crashing.

**Validates: Requirements 7.1, 7.4, 7.5**

## Error Handling

1. **策略失败**: 记录错误，尝试下一个策略
2. **超时**: 设置每个策略的超时时间，超时后尝试下一个策略
3. **依赖缺失**: 如果Crawl4AI或Playwright未安装，跳过对应策略
4. **网络错误**: 重试机制，最多3次
5. **编码错误**: 自动检测编码，回退到UTF-8

## Testing Strategy

### Unit Tests
- 测试LinkExtractor的各种提取方法
- 测试URL转换和过滤逻辑
- 测试策略选择逻辑

### Property-Based Tests
- 使用Hypothesis生成随机HTML测试链接提取
- 测试策略回退逻辑
- 测试去重和过滤逻辑

### Integration Tests
- 测试完整的多策略爬取流程
- 测试预览功能
- 测试与现有API的集成
