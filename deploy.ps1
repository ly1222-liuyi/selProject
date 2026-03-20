# 校园知识问答Agent - Windows部署脚本

Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "  校园知识问答Agent - 快速部署脚本" -ForegroundColor Cyan
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""

# 步骤1: 检查环境
Write-Host "步骤1: 检查环境..." -ForegroundColor Yellow
Write-Host ""

# 检查Python
Write-Host "检查Python..." -NoNewline
try {
    $pythonVersion = python --version 2>&1
    Write-Host " ✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host " ❌ Python未安装" -ForegroundColor Red
    exit 1
}

# 检查Docker
Write-Host "检查Docker..." -NoNewline
try {
    $dockerVersion = docker --version 2>&1
    Write-Host " ✅ $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host " ❌ Docker未安装" -ForegroundColor Red
    exit 1
}

# 检查Docker Compose
Write-Host "检查Docker Compose..." -NoNewline
try {
    $composeVersion = docker-compose --version 2>&1
    Write-Host " ✅ $composeVersion" -ForegroundColor Green
} catch {
    Write-Host " ❌ Docker Compose未安装" -ForegroundColor Red
    exit 1
}

Write-Host ""

# 步骤2: 配置环境变量
Write-Host "步骤2: 配置环境变量..." -ForegroundColor Yellow
if (Test-Path .env) {
    Write-Host "✅ .env 文件已存在" -ForegroundColor Green
} else {
    Write-Host "⚠️  .env 文件不存在，正在创建..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✅ 已创建 .env 文件" -ForegroundColor Green
    Write-Host "⚠️  请编辑 .env 文件配置必要的参数（如LLM API密钥）" -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "是否继续部署？(y/n)"
    if ($continue -ne "y") {
        Write-Host "部署已取消" -ForegroundColor Yellow
        exit 0
    }
}
Write-Host ""

# 步骤3: 启动Docker服务
Write-Host "步骤3: 启动Docker服务..." -ForegroundColor Yellow
Write-Host "正在启动 PostgreSQL, Redis, Qdrant..."
docker-compose up -d

Write-Host "等待服务启动（30秒）..."
Start-Sleep -Seconds 30

Write-Host "检查服务状态..."
docker-compose ps
Write-Host ""

# 步骤4: 安装Python依赖
Write-Host "步骤4: 检查Python依赖..." -ForegroundColor Yellow
$needInstall = $false

# 检查关键依赖
$packages = @("fastapi", "uvicorn", "sqlalchemy", "redis", "qdrant-client")
foreach ($package in $packages) {
    $installed = pip show $package 2>&1
    if ($LASTEXITCODE -ne 0) {
        $needInstall = $true
        break
    }
}

if ($needInstall) {
    Write-Host "⚠️  需要安装依赖" -ForegroundColor Yellow
    $install = Read-Host "是否安装依赖？(y/n)"
    if ($install -eq "y") {
        Write-Host "正在安装依赖..."
        pip install -r requirements.txt
    } else {
        Write-Host "⚠️  跳过依赖安装，可能导致运行失败" -ForegroundColor Yellow
    }
} else {
    Write-Host "✅ 依赖已安装" -ForegroundColor Green
}
Write-Host ""

# 步骤5: 初始化数据库（可选）
Write-Host "步骤5: 数据库初始化（可选）..." -ForegroundColor Yellow
$initDb = Read-Host "是否运行数据库迁移？(y/n)"
if ($initDb -eq "y") {
    Write-Host "正在运行数据库迁移..."
    alembic upgrade head
}
Write-Host ""

# 步骤6: 启动FastAPI应用
Write-Host "步骤6: 启动FastAPI应用..." -ForegroundColor Yellow
Write-Host ""
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host "  部署完成！" -ForegroundColor Green
Write-Host "==================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "访问以下地址测试系统：" -ForegroundColor Yellow
Write-Host "  - API文档: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  - 健康检查: http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "  - 根路径: http://localhost:8000/" -ForegroundColor Cyan
Write-Host ""
Write-Host "运行测试脚本验证部署：" -ForegroundColor Yellow
Write-Host "  python test_deployment.py" -ForegroundColor Cyan
Write-Host ""
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Yellow
Write-Host ""

# 启动FastAPI
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
