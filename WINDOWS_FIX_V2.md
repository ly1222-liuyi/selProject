# Windows修复方案 V2

## 问题分析

第一版修复（设置事件循环策略）没有完全解决问题，因为：

1. Crawl4AI在内部可能创建新的事件循环
2. Windows的`ProactorEventLoop`不支持`subprocess_exec`
3. 事件循环策略设置的时机可能不够早

## 新的修复方案

采用**线程隔离**策略：

1. 在独立线程中运行Crawl4AI
2. 为该线程创建新的事件循环
3. 在新事件循环中设置`WindowsSelectorEventLoopPolicy`
4. 完全隔离Crawl4AI的事件循环与FastAPI的事件循环

## 修改内容

### 文件：`app/api/query_agent.py`

在`crawl_url`端点中：

```python
# Windows兼容性：在新线程中运行爬虫，使用独立的事件循环
def run_crawler_in_thread():
    """在独立线程中运行爬虫，避免事件循环冲突"""
    # 为这个线程创建新的事件循环
    loop = asyncio.new_event_loop()
    
    # Windows修复：设置为SelectorEventLoop
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.set_event_loop(loop)
    
    try:
        async def crawl():
            crawler = CrawlerService(kb_service)
            # ... 爬虫逻辑 ...
        
        return loop.run_until_complete(crawl())
    finally:
        loop.close()

# 在线程池中执行爬虫
with ThreadPoolExecutor(max_workers=1) as executor:
    future = executor.submit(run_crawler_in_thread)
    crawl_result = future.result(timeout=300)  # 5分钟超时
```

## 优势

1. **完全隔离**：Crawl4AI运行在独立的线程和事件循环中
2. **不影响主应用**：FastAPI的事件循环不受影响
3. **超时控制**：设置5分钟超时，避免无限等待
4. **兼容性好**：适用于所有Windows版本

## 应用修复

### 步骤1：重启后端服务

```powershell
# 方式1：自动重启
.\force_restart_backend.ps1

# 方式2：手动重启
# 1. 在后端终端按 Ctrl+C
# 2. 运行：.\start_server.ps1
```

### 步骤2：验证修复

```powershell
python test_windows_fix.py
```

**预期结果**：
```
✅ 后端服务正常
✅ 爬取成功!
   - 爬取页面数: 1
   - 创建文档数: 1
```

## 技术细节

### 为什么使用线程池？

1. **事件循环隔离**：每个线程可以有自己的事件循环
2. **避免冲突**：Crawl4AI的事件循环不会影响FastAPI
3. **超时控制**：可以设置超时时间，避免阻塞

### 为什么不直接修改Crawl4AI？

1. Crawl4AI是第三方库，不应该修改其源码
2. 线程隔离是更通用的解决方案
3. 不影响其他功能的正常运行

### 性能影响

- **轻微开销**：创建线程和事件循环有小的性能开销
- **可接受**：爬取本身是耗时操作，线程开销可忽略
- **稳定性提升**：避免了事件循环冲突，提高了稳定性

## 故障排除

### 如果仍然报错？

1. **确认重启**：确保后端服务已完全重启
2. **检查日志**：查看后端日志中的详细错误信息
3. **测试爬虫**：运行 `python test_crawler_direct.py` 测试爬虫本身
4. **检查依赖**：确认 `crawl4ai` 版本正确安装

### 如果超时？

- 默认超时5分钟（300秒）
- 如果需要更长时间，修改 `timeout=300` 参数
- 或者减少 `max_pages` 参数

## 相关文件

- `app/api/query_agent.py` - 爬取API端点（已修复）
- `app/main.py` - 主应用文件（保留事件循环策略设置）
- `test_windows_fix.py` - 验证脚本
- `force_restart_backend.ps1` - 自动重启脚本

## 下一步

修复验证成功后：

1. ✅ 在前端测试URL爬取功能
2. ✅ 验证爬取的内容是否正确存入知识库
3. ✅ 测试爬取后的知识检索功能
4. ✅ 测试递归爬取（多层链接）
