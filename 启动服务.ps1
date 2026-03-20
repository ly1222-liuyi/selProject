# 河北大学智脑后台 - 启动脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  正在启动服务..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. 启动 Docker 容器
Write-Host "1. 启动 Docker 容器 (PostgreSQL, Redis, Qdrant)..." -ForegroundColor Yellow
Write-Host "   请等待 Docker Desktop 启动完成..." -ForegroundColor Gray
Start-Sleep -Seconds 10

docker-compose up -d
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✅ Docker 容器已启动" -ForegroundColor Green
} else {
    Write-Host "   ⚠️ Docker 容器启动失败，请检查 Docker Desktop 是否运行" -ForegroundColor Red
    Write-Host "   提示: 请手动启动 Docker Desktop，然后重新运行此脚本" -ForegroundColor Yellow
    Read-Host "按 Enter 键退出"
    exit 1
}

Write-Host ""
Start-Sleep -Seconds 5

# 2. 启动后端服务
Write-Host "2. 启动后端服务..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
Write-Host "   ✅ 后端服务已在新窗口中启动" -ForegroundColor Green

Write-Host ""
Start-Sleep -Seconds 3

# 3. 启动前端服务
Write-Host "3. 启动前端服务..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\frontend'; npm run dev"
Write-Host "   ✅ 前端服务已在新窗口中启动" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  所有服务已启动！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "服务地址:" -ForegroundColor Cyan
Write-Host "  前端: http://localhost:3000" -ForegroundColor White
Write-Host "  后端: http://localhost:8000" -ForegroundColor White
Write-Host "  API文档: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "⚠️ 注意: 请勿关闭弹出的 PowerShell 窗口" -ForegroundColor Yellow
Write-Host ""
Write-Host "提示: 前端需要等待 10-20 秒编译完成" -ForegroundColor Gray
Write-Host ""
Read-Host "按 Enter 键关闭本窗口"
