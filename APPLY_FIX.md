# 🔧 应用Windows修复

## 快速修复步骤

已修复Windows上的URL爬取500错误问题。请按以下步骤应用修复：

### 步骤1：重启后端服务

**选项A：使用重启脚本（推荐）**
```powershell
.\restart_backend.ps1
```

**选项B：手动重启**
1. 在运行后端的终端按 `Ctrl+C` 停止服务
2. 重新运行：
   ```powershell
   .\start_server.ps1
   ```

### 步骤2：验证修复

运行测试脚本：
```powershell
python test_windows_fix.py
```

**预期输出**：
```
✅ 后端服务正常
✅ 爬取成功!
   - 爬取页面数: 1
   - 创建文档数: 1
```

### 步骤3：测试前端

1. 确保前端正在运行（如果没有，运行 `cd frontend; npm run dev`）
2. 打开浏览器：http://localhost:5173
3. 在知识检索页面测试URL爬取功能

---

## 修复内容

在 `app/main.py` 中添加了Windows事件循环兼容性代码：

```python
import sys
import asyncio

# Windows兼容性修复
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
```

这个修复解决了Crawl4AI在Windows上与uvicorn事件循环不兼容的问题。

---

## 需要帮助？

查看详细文档：`WINDOWS_FIX_GUIDE.md`
