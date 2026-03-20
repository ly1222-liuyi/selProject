# 🔄 重启后端服务说明

## 当前状态

✅ 代码已修复（`app/main.py` 已添加Windows事件循环策略）
❌ 后端服务需要重启才能应用修复

## 重启步骤

### 方法1：在后端终端窗口重启

1. **找到运行后端的终端窗口**
   - 查找显示 `uvicorn` 或 `INFO: Application startup complete` 的窗口

2. **停止后端服务**
   - 在该终端窗口按 `Ctrl+C`
   - 等待服务完全停止

3. **重新启动后端**
   ```powershell
   .\start_server.ps1
   ```
   
   或者手动启动：
   ```powershell
   .\.venv\Scripts\Activate.ps1
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### 方法2：使用任务管理器强制停止

如果找不到后端终端窗口：

1. **打开任务管理器**
   - 按 `Ctrl+Shift+Esc`

2. **找到Python进程**
   - 在"详细信息"标签页
   - 找到PID为 `41148` 的进程
   - 或者找到所有名为 `python.exe` 的进程

3. **结束进程**
   - 右键点击 → 结束任务

4. **重新启动后端**
   - 打开新的PowerShell窗口
   - 进入项目目录：`cd C:\Users\刘亿\Desktop\selProject`
   - 运行：`.\start_server.ps1`

### 方法3：使用PowerShell命令停止

在新的PowerShell窗口运行：

```powershell
# 停止后端进程
Stop-Process -Id 41148 -Force

# 等待2秒
Start-Sleep -Seconds 2

# 重新启动
.\start_server.ps1
```

## 验证重启成功

重启后，运行测试脚本：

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

## 如何确认修复已生效？

重启后，后端启动日志应该显示：
```
🚀 正在初始化应用...
✅ 数据库初始化完成
✅ Qdrant向量数据库初始化完成
INFO: Application startup complete.
```

没有任何关于事件循环或asyncio的错误信息。

## 常见问题

### Q: 找不到后端终端窗口怎么办？

使用方法2（任务管理器）或方法3（PowerShell命令）强制停止进程。

### Q: 重启后还是500错误？

1. 确认后端完全停止（检查端口8000是否被占用）
2. 确认使用的是最新代码（`app/main.py`包含事件循环修复）
3. 查看后端启动日志是否有错误
4. 运行 `python test_crawler_direct.py` 测试爬虫功能本身

### Q: 如何查看后端日志？

后端日志在终端窗口实时显示，也可以查看：
```powershell
Get-Content logs/app.log -Tail 50
```

## 下一步

重启成功并验证通过后：

1. ✅ 测试URL爬取功能
2. ✅ 在前端测试完整流程
3. ✅ 验证爬取的内容是否正确存入知识库
