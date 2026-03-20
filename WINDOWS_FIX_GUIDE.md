# Windows事件循环修复指南

## 问题描述

在Windows系统上，Crawl4AI使用asyncio时与uvicorn的事件循环不兼容，导致URL爬取API返回500错误。

**错误原因**：
- Windows上的asyncio默认使用`ProactorEventLoop`
- Crawl4AI需要`SelectorEventLoop`
- 两者不兼容导致`NotImplementedError`异常

## 修复方案

已在`app/main.py`中添加Windows兼容性修复代码：

```python
import sys
import asyncio

# Windows兼容性修复：设置事件循环策略
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
```

## 应用修复

### 方法1：使用PowerShell脚本重启（推荐）

1. **停止当前后端服务**（如果正在运行）
   - 在运行后端的终端窗口按 `Ctrl+C`

2. **重新启动后端服务**
   ```powershell
   .\start_server.ps1
   ```

### 方法2：手动重启

1. **停止当前后端服务**
   - 在运行后端的终端窗口按 `Ctrl+C`

2. **激活虚拟环境**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. **启动后端服务**
   ```powershell
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## 验证修复

重启后端服务后，运行测试脚本验证修复是否成功：

```powershell
python test_windows_fix.py
```

**预期结果**：
```
✅ 爬取成功!
   - 爬取页面数: 1
   - 创建文档数: 1
   - 更新文档数: 0
   - 消息: 成功爬取 1 个页面
```

## 测试URL爬取功能

### 通过前端测试

1. 打开前端页面：http://localhost:5173
2. 在知识检索页面，选择"URL爬取"模式
3. 输入URL（例如：https://www.baidu.com）
4. 点击搜索或按Enter键
5. 等待爬取完成，查看统计信息

### 通过API测试

```powershell
python test_crawl_url_api.py
```

## 常见问题

### Q1: 重启后仍然报500错误？

**解决方案**：
1. 确认后端服务已完全停止
2. 检查是否有多个Python进程在运行
3. 使用任务管理器结束所有Python进程
4. 重新启动后端服务

### Q2: 如何确认修复已生效？

**检查方法**：
1. 查看后端启动日志，应该没有事件循环相关的错误
2. 运行`test_windows_fix.py`，应该返回成功
3. 前端测试URL爬取功能，应该能正常爬取

### Q3: 爬取速度很慢？

**说明**：
- 这是正常现象，爬取需要时间
- 每个页面爬取后会等待1秒（限流）
- 可以在前端看到"正在爬取..."的提示
- 爬取完成后会显示统计信息

## 技术细节

### 为什么需要修改事件循环策略？

1. **ProactorEventLoop**（Windows默认）：
   - 基于IOCP（I/O Completion Ports）
   - 不支持`subprocess_exec`
   - Crawl4AI的某些功能依赖子进程

2. **SelectorEventLoop**：
   - 基于select/poll
   - 支持`subprocess_exec`
   - 与Crawl4AI完全兼容

### 修复的影响范围

- 只影响Windows系统
- 不影响Linux/Mac系统
- 不影响其他功能
- 只在应用启动时设置一次

## 相关文件

- `app/main.py` - 主应用文件（已修复）
- `app/api/query_agent.py` - 爬取API端点
- `app/services/crawler.py` - 爬虫服务实现
- `test_windows_fix.py` - 修复验证脚本
- `test_crawl_url_api.py` - API测试脚本

## 下一步

修复验证成功后，您可以：

1. 正常使用URL爬取功能
2. 在前端测试各种URL
3. 查看爬取的文档是否正确存入知识库
4. 测试爬取后的知识检索功能
