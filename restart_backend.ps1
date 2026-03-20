# 重启后端服务脚本
# 用于应用Windows事件循环修复

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host "=" * 59 -ForegroundColor Cyan
Write-Host "重启后端服务（应用Windows修复）" -ForegroundColor Yellow
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host "=" * 59 -ForegroundColor Cyan
Write-Host ""

# 1. 停止现有的后端进程
Write-Host "1. 停止现有的后端进程..." -ForegroundColor Cyan
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*uvicorn*" -or $_.CommandLine -like "*app.main*" }

if ($pythonProcesses) {
    Write-Host "   找到 $($pythonProcesses.Count) 个后端进程，正在停止..." -ForegroundColor Yellow
    $pythonProcesses | Stop-Process -Force
    Start-Sleep -Seconds 2
    Write-Host "   ✅ 后端进程已停止" -ForegroundColor Green
} else {
    Write-Host "   ℹ️  没有找到运行中的后端进程" -ForegroundColor Gray
}

# 2. 检查虚拟环境
Write-Host ""
Write-Host "2. 检查虚拟环境..." -ForegroundColor Cyan
if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    Write-Host "   ✅ 虚拟环境存在" -ForegroundColor Green
} else {
    Write-Host "   ❌ 虚拟环境不存在，请先运行: python -m venv .venv" -ForegroundColor Red
    exit 1
}

# 3. 启动后端服务
Write-Host ""
Write-Host "3. 启动后端服务..." -ForegroundColor Cyan
Write-Host "   提示：按 Ctrl+C 可停止服务" -ForegroundColor Gray
Write-Host ""

# 激活虚拟环境并启动服务
& .\.venv\Scripts\Activate.ps1
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ 虚拟环境已激活" -ForegroundColor Green
    Write-Host ""
    Write-Host "=" -NoNewline -ForegroundColor Cyan
    Write-Host "=" * 59 -ForegroundColor Cyan
    Write-Host "后端服务启动中..." -ForegroundColor Yellow
    Write-Host "=" -NoNewline -ForegroundColor Cyan
    Write-Host "=" * 59 -ForegroundColor Cyan
    Write-Host ""
    
    # 启动uvicorn
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
} else {
    Write-Host "   ❌ 虚拟环境激活失败" -ForegroundColor Red
    exit 1
}
