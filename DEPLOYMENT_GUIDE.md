# 部署指南

本文档提供详细的部署步骤和测试方法。

## 快速开始（推荐）

### Windows用户

```powershell
# 1. 运行部署脚本
.\deploy.ps1

# 脚本会自动：
# - 检查环境（Python、Docker）
# - 配置环境变量
# - 启动Docker服务
# - 安装依赖
# - 启动FastAPI应用
```

### 手动部署

如果自动脚本失败，可以按以下步骤手动部署：

## 详细部署步骤

### 步骤1: 环境准备

**必需软件**:
- Python 3.11+
- Docker Desktop
- Git

**检查环境**:
```bash
python --version  # 应该显示 Python 3.11+
docker --version  # 应该显示 Docker version
docker-compose --version  # 应该显示 docker-compose version
```

### 步骤2: 克隆项目（如果还没有）

```bash
git clone <repository-url>
cd campus-knowledge-agent
```

### 步骤3: 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件
notepad .env  # Windows
```

**最小配置**（不使用LLM和网络搜索）:
```bash
# 数据库配置（使用Docker默认值）
DATABASE_URL=postgresql://postgres:password@localhost:5432/campus_knowledge
REDIS_URL=redis://localhost:6379/0
QDRANT_HOST=localhost
QDRANT_PORT=6333

# 禁用可选功能
LLM_ENABLED=false
WEB_SEARCH_ENABLED=false
```

**完整配置**（使用所有功能）:
```bash
# 数据库配置
DATABASE_URL=postgresql://postgres:password@localhost:5432/campus_knowledge
REDIS_URL=redis://localhost:6379/0
QDRANT_HOST=localhost
QDRANT_PORT=6333

# LLM配置（选择一个）
LLM_PROVIDER=openai  # 或 ollama, xinference
LLM_ENABLED=true
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-3.5-turbo

# 网络搜索配置（选择一个）
WEB_SEARCH_PROVIDER=searxng  # 或 tavily
WEB_SEARCH_ENABLED=true
SEARXNG_BASE_URL=http://localhost:8080
```

### 步骤4: 启动Docker服务

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

**等待服务启动**（约30秒），确保所有服务状态为 `healthy`。

### 步骤5: 安装Python依赖

```bash
# 安装依赖
pip install -r requirements.txt

# 或使用虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 步骤6: 初始化数据库（可选）

```bash
# 运行数据库迁移
alembic upgrade head
```

如果没有安装alembic，可以跳过这一步，应用启动时会自动初始化。

### 步骤7: 启动FastAPI应用

```bash
# 开发模式（自动重载）
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用简化命令
python app/main.py
```

**预期输出**:
```
🚀 正在初始化应用...
✅ 数据库初始化完成
✅ Qdrant向量数据库初始化完成
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

## 验证部署

### 方法1: 运行简单测试

```bash
# 测试核心功能（不需要启动服务）
python test_simple.py
```

**预期输出**:
```
============================================================
  校园知识问答Agent - 简单测试
============================================================

测试1: 检查核心模块导入...
  ✅ 配置模块
  ✅ Query Agent
  ✅ 检索服务
  ✅ 爬虫服务
  ✅ 监控服务

测试2: 检查配置...
  应用名称: Campus Knowledge Agent
  应用版本: 0.1.0
  ...

🎉 所有测试通过！核心功能正常！
```

### 方法2: 运行部署测试

```bash
# 测试API端点（需要启动服务）
python test_deployment.py
```

**预期输出**:
```
==========================================================
  校园知识问答Agent - 部署测试
==========================================================

1. 基础连接测试
✅ PASS - 根路径访问
✅ PASS - 健康检查

2. 监控API测试
✅ PASS - 监控健康检查
✅ PASS - 查询日志
✅ PASS - 获取告警
✅ PASS - 获取指标

...

🎉 所有测试通过！系统部署成功！
```

### 方法3: 浏览器访问

打开浏览器访问以下地址：

1. **API文档**: http://localhost:8000/docs
   - 查看所有可用的API端点
   - 在线测试API

2. **健康检查**: http://localhost:8000/health
   - 查看服务状态
   - 验证数据库连接

3. **根路径**: http://localhost:8000/
   - 查看基本信息

### 方法4: 使用curl测试

```bash
# 测试健康检查
curl http://localhost:8000/health

# 测试查询分析
curl "http://localhost:8000/api/retrieval/analyze?query=如何申请奖学金"

# 测试监控日志
curl http://localhost:8000/api/monitoring/logs?limit=10

# 测试智能问答（需要配置LLM）
curl -X POST "http://localhost:8000/api/query/answer" \
  -H "Content-Type: application/json" \
  -d '{"query": "如何申请奖学金", "user_id": "test_user"}'
```

## 常见问题排查

### 问题1: Docker服务启动失败

**症状**: `docker-compose up -d` 失败

**解决方案**:
```bash
# 检查Docker是否运行
docker ps

# 检查端口是否被占用
netstat -ano | findstr "5432"  # PostgreSQL
netstat -ano | findstr "6379"  # Redis
netstat -ano | findstr "6333"  # Qdrant

# 清理并重启
docker-compose down -v
docker-compose up -d
```

### 问题2: Python依赖安装失败

**症状**: `pip install` 失败

**解决方案**:
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装特定依赖
pip install psycopg2-binary  # PostgreSQL驱动
```

### 问题3: 数据库连接失败

**症状**: `ModuleNotFoundError: No module named 'psycopg2'`

**解决方案**:
```bash
pip install psycopg2-binary
```

### 问题4: FastAPI启动失败

**症状**: 应用启动时报错

**解决方案**:
```bash
# 检查环境变量
cat .env  # Linux/Mac
type .env  # Windows

# 检查端口是否被占用
netstat -ano | findstr "8000"

# 使用不同端口
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### 问题5: LLM功能不可用

**症状**: 智能问答返回错误

**解决方案**:

1. **检查配置**:
```bash
# 查看.env文件
LLM_ENABLED=true
LLM_PROVIDER=openai
OPENAI_API_KEY=your-api-key-here
```

2. **测试API密钥**:
```bash
# OpenAI
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer your-api-key-here"

# Ollama
curl http://localhost:11434/api/tags
```

3. **禁用LLM**（如果不需要）:
```bash
LLM_ENABLED=false
```

### 问题6: 网络搜索不可用

**症状**: 网络搜索返回错误

**解决方案**:

1. **检查配置**:
```bash
WEB_SEARCH_ENABLED=true
WEB_SEARCH_PROVIDER=searxng
SEARXNG_BASE_URL=http://localhost:8080
```

2. **测试搜索引擎**:
```bash
# SearXNG
curl "http://localhost:8080/search?q=test&format=json"

# Tavily
curl -X POST "https://api.tavily.com/search" \
  -H "Content-Type: application/json" \
  -d '{"api_key": "your-key", "query": "test"}'
```

3. **禁用网络搜索**（如果不需要）:
```bash
WEB_SEARCH_ENABLED=false
```

## 停止服务

```bash
# 停止FastAPI应用
# 按 Ctrl+C

# 停止Docker服务
docker-compose down

# 停止并删除所有数据
docker-compose down -v
```

## 生产部署建议

### 1. 使用生产级WSGI服务器

```bash
# 安装gunicorn
pip install gunicorn

# 启动应用
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### 2. 配置Nginx反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 3. 配置HTTPS

```bash
# 使用Let's Encrypt
certbot --nginx -d your-domain.com
```

### 4. 配置系统服务

创建 `/etc/systemd/system/campus-agent.service`:

```ini
[Unit]
Description=Campus Knowledge Agent
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/app
ExecStart=/path/to/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
sudo systemctl enable campus-agent
sudo systemctl start campus-agent
sudo systemctl status campus-agent
```

### 5. 配置监控

- 使用Prometheus收集指标
- 使用Grafana可视化
- 配置告警规则

### 6. 配置日志

```python
# 在.env中配置
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### 7. 数据备份

```bash
# 备份PostgreSQL
docker exec campus-knowledge-postgres pg_dump -U postgres campus_knowledge > backup.sql

# 备份Qdrant
docker exec campus-knowledge-qdrant tar -czf /tmp/qdrant-backup.tar.gz /qdrant/storage
docker cp campus-knowledge-qdrant:/tmp/qdrant-backup.tar.gz ./qdrant-backup.tar.gz
```

## 下一步

1. **添加测试数据**: 使用爬虫API添加一些政策文档
2. **配置LLM**: 选择并配置一个LLM提供商
3. **测试完整流程**: 测试从查询到答案的完整流程
4. **查看文档**: 阅读 `API_USAGE.md` 了解更多API使用方法
5. **监控系统**: 配置Prometheus和Grafana监控

## 获取帮助

- 查看 `QUICK_START.md` 快速开始
- 查看 `API_USAGE.md` API使用文档
- 查看 `CURRENT_STATUS.md` 项目状态
- 提交Issue到项目仓库
