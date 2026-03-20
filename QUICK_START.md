# 快速开始指南

本指南将帮助你快速部署和测试校园知识问答Agent系统。

## 前置要求

- Python 3.11+
- Docker 和 Docker Compose
- Git

## 快速部署步骤

### 1. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，配置必要的参数
# 最小配置只需要设置LLM提供商
```

**最小配置示例**（使用Ollama本地LLM）：

```bash
# .env文件
LLM_PROVIDER=ollama
LLM_ENABLED=false  # 如果没有LLM，先设置为false
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# 网络搜索（可选）
WEB_SEARCH_ENABLED=false  # 如果没有搜索引擎，先设置为false
```

### 2. 启动基础服务（Docker）

```bash
# 启动PostgreSQL、Redis、Qdrant
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

等待所有服务健康检查通过（约30秒）。

### 3. 安装Python依赖

```bash
# 安装依赖
pip install -r requirements.txt

# 或使用虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 4. 初始化数据库

```bash
# 运行数据库迁移
alembic upgrade head
```

### 5. 启动FastAPI应用

```bash
# 开发模式（自动重载）
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用简化命令
python app/main.py
```

### 6. 验证部署

打开浏览器访问：

- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **根路径**: http://localhost:8000/

## 快速测试

### 测试1: 健康检查

```bash
curl http://localhost:8000/health
```

**预期响应**:
```json
{
  "status": "healthy",
  "redis": "connected",
  "qdrant": "connected"
}
```

### 测试2: 查询分析

```bash
curl -X GET "http://localhost:8000/api/retrieval/analyze?query=如何申请奖学金"
```

**预期响应**:
```json
{
  "keywords": ["申请", "奖学金"],
  "intent": "query",
  "entities": []
}
```

### 测试3: 监控API

```bash
# 查询日志
curl http://localhost:8000/api/monitoring/logs?limit=10

# 获取指标
curl http://localhost:8000/api/monitoring/metrics

# 获取告警
curl http://localhost:8000/api/monitoring/alerts
```

### 测试4: 智能问答（需要LLM）

如果你配置了LLM（OpenAI、Ollama或Xinference），可以测试智能问答：

```bash
curl -X POST "http://localhost:8000/api/query/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何申请奖学金",
    "user_id": "test_user"
  }'
```

**预期响应**:
```json
{
  "content": "根据学校政策...",
  "sources": [...],
  "confidence": 0.85,
  "retrieval_method": "knowledge_base",
  "timestamp": "2025-12-30T..."
}
```

## 使用Swagger UI测试

1. 打开浏览器访问: http://localhost:8000/docs
2. 你会看到所有可用的API端点
3. 点击任意端点，然后点击"Try it out"
4. 填写参数，点击"Execute"
5. 查看响应结果

## 可用的API端点

### 健康检查
- `GET /` - 根路径
- `GET /health` - 健康检查

### 查询API
- `POST /api/query/answer` - 智能问答

### 检索API
- `POST /api/retrieval/search` - 文档搜索
- `GET /api/retrieval/analyze` - 查询分析

### 爬虫API
- `GET /api/crawler/tasks` - 列出爬虫任务
- `GET /api/crawler/tasks/{id}/status` - 获取任务状态
- `POST /api/crawler/tasks/{id}/trigger` - 触发任务

### 监控API
- `GET /api/monitoring/logs` - 查询日志
- `GET /api/monitoring/alerts` - 获取告警
- `GET /api/monitoring/metrics` - 获取指标
- `GET /api/monitoring/health` - 监控健康检查

## 常见问题

### 1. 数据库连接失败

**问题**: `ModuleNotFoundError: No module named 'psycopg2'`

**解决**:
```bash
pip install psycopg2-binary
```

### 2. Redis连接失败

**问题**: Redis连接超时

**解决**:
```bash
# 检查Redis是否运行
docker-compose ps redis

# 重启Redis
docker-compose restart redis
```

### 3. Qdrant连接失败

**问题**: Qdrant连接失败

**解决**:
```bash
# 检查Qdrant是否运行
docker-compose ps qdrant

# 重启Qdrant
docker-compose restart qdrant
```

### 4. LLM未配置

**问题**: 智能问答返回错误

**解决**: 在`.env`文件中配置LLM提供商：

**选项1: 使用OpenAI**
```bash
LLM_PROVIDER=openai
LLM_ENABLED=true
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-3.5-turbo
```

**选项2: 使用Ollama（本地）**
```bash
# 先安装Ollama: https://ollama.ai/
# 然后拉取模型: ollama pull llama2

LLM_PROVIDER=ollama
LLM_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

**选项3: 使用Xinference（私有部署）**
```bash
# 先安装Xinference: pip install xinference
# 启动服务: xinference-local --host 0.0.0.0 --port 9997

LLM_PROVIDER=xinference
LLM_ENABLED=true
XINFERENCE_BASE_URL=http://localhost:9997
XINFERENCE_LLM_MODEL=qwen2-instruct
```

### 5. 网络搜索未配置

如果不需要网络搜索功能，可以禁用：

```bash
WEB_SEARCH_ENABLED=false
```

如果需要，配置搜索引擎：

**选项1: SearXNG（推荐本地部署）**
```bash
WEB_SEARCH_PROVIDER=searxng
WEB_SEARCH_ENABLED=true
SEARXNG_BASE_URL=http://localhost:8080
```

**选项2: Tavily（云服务）**
```bash
WEB_SEARCH_PROVIDER=tavily
WEB_SEARCH_ENABLED=true
TAVILY_API_KEY=your-api-key-here
```

## 停止服务

```bash
# 停止FastAPI应用
# 按 Ctrl+C

# 停止Docker服务
docker-compose down

# 停止并删除数据
docker-compose down -v
```

## 下一步

1. **添加测试数据**: 使用爬虫API添加一些政策文档
2. **配置LLM**: 选择并配置一个LLM提供商
3. **测试完整流程**: 测试从查询到答案的完整流程
4. **查看文档**: 阅读 `API_USAGE.md` 了解更多API使用方法

## 生产部署建议

1. **使用环境变量**: 不要在代码中硬编码敏感信息
2. **配置HTTPS**: 使用Nginx或Traefik配置SSL证书
3. **限制CORS**: 在`app/main.py`中限制允许的域名
4. **配置日志**: 使用专业的日志收集系统
5. **监控告警**: 配置Prometheus和Grafana
6. **备份数据**: 定期备份PostgreSQL和Qdrant数据

## 获取帮助

- 查看 `CURRENT_STATUS.md` 了解项目状态
- 查看 `API_USAGE.md` 了解API使用方法
- 查看 `CHECKPOINT_13_SUMMARY.md` 了解系统功能
- 提交Issue到项目仓库
