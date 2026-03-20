# 启动FastAPI服务器

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "  校园知识问答Agent - 启动服务器" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "正在启动FastAPI应用..." -ForegroundColor Yellow
Write-Host ""
Write-Host "访问以下地址：" -ForegroundColor Green
Write-Host "  - API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  - 健康检查: http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "  - 根路径: http://localhost:8000/" -ForegroundColor Cyan
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
