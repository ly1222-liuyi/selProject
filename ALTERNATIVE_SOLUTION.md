# 替代方案：使用requests+BeautifulSoup

## 问题分析

经过多次尝试，发现根本问题：

1. **Python 3.13 + Windows**：asyncio的子进程支持有限
2. **Crawl4AI依赖Playwright**：Playwright需要启动浏览器子进程
3. **无法绕过**：即使设置`WindowsSelectorEventLoopPolicy`也无法解决

## 替代方案

使用更简单、更可靠的爬取方案：

### 方案A：requests + BeautifulSoup（推荐）

**优点**：
- ✅ 不需要浏览器
- ✅ 不需要子进程
- ✅ 完全兼容Windows
- ✅ 速度更快
- ✅ 资源占用更少

**缺点**：
- ❌ 无法处理JavaScript渲染的页面
- ❌ 无法处理动态内容

**适用场景**：
- 静态HTML页面
- 新闻网站
- 文档网站
- 大部分内容网站

### 方案B：保留Crawl4AI，但仅在Linux/Mac上使用

**实现**：
- Windows：使用requests + BeautifulSoup
- Linux/Mac：使用Crawl4AI

## 推荐实现

修改`app/services/crawler.py`，添加简单爬虫实现：

```python
import requests
from bs4 import BeautifulSoup

class SimpleCrawler:
    """简单的HTTP爬虫（不依赖浏览器）"""
    
    async def crawl_url(self, url: str) -> dict:
        """爬取单个URL"""
        try:
            # 使用requests获取页面
            response = requests.get(url, timeout=30, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            response.raise_for_status()
            
            # 解析HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 提取文本
            text = soup.get_text(separator='\n', strip=True)
            
            # 提取标题
            title = soup.title.string if soup.title else url
            
            # 提取链接
            links = [a.get('href') for a in soup.find_all('a', href=True)]
            
            return {
                'success': True,
                'content': text,
                'title': title,
                'links': links,
                'html': response.text
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
```

## 实施步骤

1. 安装依赖：
   ```bash
   pip install requests beautifulsoup4
   ```

2. 修改`crawler.py`添加SimpleCrawler

3. 在`query_agent.py`中根据平台选择爬虫：
   ```python
   if sys.platform == 'win32':
       # Windows: 使用简单爬虫
       crawler = SimpleCrawler(kb_service)
   else:
       # Linux/Mac: 使用Crawl4AI
       crawler = CrawlerService(kb_service)
   ```

## 优势

1. **立即可用**：无需等待Crawl4AI修复
2. **稳定可靠**：requests是成熟的库
3. **性能更好**：不需要启动浏览器
4. **资源占用少**：内存和CPU占用更低

## 下一步

是否采用这个替代方案？

- **选项1**：实现SimpleCrawler（推荐，快速解决）
- **选项2**：继续尝试修复Crawl4AI（可能需要更多时间）
- **选项3**：降级Python版本到3.11或3.10（可能解决问题）
