# 服务状态检查脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  检查服务状态..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Docker 容器
Write-Host "1. Docker 容器状态:" -ForegroundColor Yellow
docker-compose ps
Write-Host ""

# 检查后端
Write-Host "2. 后端服务 (http://localhost:8000):" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/docs" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ 后端服务正常运行" -ForegroundColor Green
    }
} catch {
    Write-Host "   ❌ 后端服务未响应" -ForegroundColor Red
}
Write-Host ""

# 检查前端
Write-Host "3. 前端服务 (http://localhost:3000):" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "   ✅ 前端服务正常运行" -ForegroundColor Green
    }
} catch {
    Write-Host "   ⚠️ 前端服务未响应（可能还在编译中）" -ForegroundColor Yellow
}
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "提示: 如果前端未响应，请等待 10-20 秒后再试" -ForegroundColor Gray
Write-Host ""
Read-Host "按 Enter 键退出"
