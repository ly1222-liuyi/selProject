# 河北大学智脑后台 - 一键启动脚本 (Simplified)
# 此脚本用于启动后端和前端服务

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  正在启动服务..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 启动 Docker 容器 (如果未运行)
Write-Host "检查并启动 Docker 容器..." -ForegroundColor Yellow
docker-compose up -d

# 启动后端
Write-Host "🚀 启动后端服务..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
Write-Host "✅ 后端已启动" -ForegroundColor Green

# 启动前端
Write-Host "🚀 启动前端服务..." -ForegroundColor Yellow
Set-Location frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "npm run dev"
Set-Location ..
Write-Host "✅ 前端已启动" -ForegroundColor Green

Write-Host ""
Write-Host "⚠️ 注意: 为了保证服务正常运行，请勿关闭弹出的 PowerShell 窗口。" -ForegroundColor Yellow
Write-Host ""
Write-Host "服务地址:"
Write-Host "  前端: http://localhost:3000"
Write-Host "  后端: http://localhost:8000"
Write-Host ""
Read-Host "按 Enter 键退出本窗口"
