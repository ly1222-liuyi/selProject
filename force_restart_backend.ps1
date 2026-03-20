# 强制重启后端服务
# 自动停止现有进程并重新启动

Write-Host ""
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "强制重启后端服务" -ForegroundColor Yellow
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

# 1. 停止占用8000端口的进程
Write-Host "1. 检查端口8000..." -ForegroundColor Cyan

$connections = netstat -ano | Select-String ":8000.*LISTENING"
if ($connections) {
    $pidMatch = $connections -match "LISTENING\s+(\d+)"
    if ($pidMatch) {
        $pid = $matches[1]
        Write-Host "   找到进程 PID: $pid" -ForegroundColor Yellow
        
        try {
            Stop-Process -Id $pid -Force -ErrorAction Stop
            Write-Host "   ✅ 进程已停止" -ForegroundColor Green
            Start-Sleep -Seconds 2
        } catch {
            Write-Host "   ❌ 停止进程失败: $_" -ForegroundColor Red
            Write-Host "   请手动在任务管理器中结束进程 $pid" -ForegroundColor Yellow
            exit 1
        }
    }
} else {
    Write-Host "   ℹ️  端口8000未被占用" -ForegroundColor Gray
}

# 2. 确保所有Python uvicorn进程都已停止
Write-Host ""
Write-Host "2. 清理残留进程..." -ForegroundColor Cyan

$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $uvicornProcesses = $pythonProcesses | Where-Object { 
        $cmdLine = (Get-WmiObject Win32_Process -Filter "ProcessId = $($_.Id)").CommandLine
        $cmdLine -like "*uvicorn*" -or $cmdLine -like "*app.main*"
    }
    
    if ($uvicornProcesses) {
        Write-Host "   找到 $($uvicornProcesses.Count) 个uvicorn进程" -ForegroundColor Yellow
        $uvicornProcesses | ForEach-Object {
            Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue
        }
        Start-Sleep -Seconds 2
        Write-Host "   ✅ 进程已清理" -ForegroundColor Green
    } else {
        Write-Host "   ℹ️  没有找到uvicorn进程" -ForegroundColor Gray
    }
}

# 3. 验证端口已释放
Write-Host ""
Write-Host "3. 验证端口释放..." -ForegroundColor Cyan

$stillListening = netstat -ano | Select-String ":8000.*LISTENING"
if ($stillListening) {
    Write-Host "   ⚠️  端口8000仍被占用" -ForegroundColor Red
    Write-Host "   请手动检查并关闭占用端口的程序" -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "   ✅ 端口8000已释放" -ForegroundColor Green
}

# 4. 检查虚拟环境
Write-Host ""
Write-Host "4. 检查虚拟环境..." -ForegroundColor Cyan

if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    Write-Host "   ✅ 虚拟环境存在" -ForegroundColor Green
} else {
    Write-Host "   ❌ 虚拟环境不存在" -ForegroundColor Red
    Write-Host "   请先创建虚拟环境: python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

# 5. 启动后端服务
Write-Host ""
Write-Host "5. 启动后端服务..." -ForegroundColor Cyan
Write-Host "   提示：按 Ctrl+C 可停止服务" -ForegroundColor Gray
Write-Host ""
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "后端服务启动中（已应用Windows修复）..." -ForegroundColor Yellow
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

# 激活虚拟环境并启动
& .\.venv\Scripts\Activate.ps1

# 启动uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
