# Campus Knowledge Agent - 校园知识问答Agent系统

智能校园政策咨询服务，通过爬虫技术构建统一知识库，结合多层检索策略为高校师生提供准确、及时的答疑服务。

## 功能特性

- 🕷️ **智能爬虫**: 使用Crawl4AI自动采集各学院网站政策信息
- 🔍 **多层检索**: 知识库 → 网络搜索 → AI自动化操作的三层检索策略
- 🤖 **AI驱动**: 基于LLM的智能答案生成
- 📊 **向量检索**: 使用Qdrant进行高效语义检索
- 🎭 **实时操作**: Playwright MCP实现AI驱动的网页自动化
- 📈 **监控告警**: 完整的日志和性能监控系统

## 技术栈

- **后端框架**: FastAPI + Python 3.11+
- **数据库**: PostgreSQL (元数据) + Qdrant (向量检索)
- **缓存/队列**: Redis + Celery
- **爬虫**: Crawl4AI
- **AI**: LangChain + OpenAI
- **自动化**: Playwright

## 功能特性

### 核心功能

1. **智能问答系统 (Query Agent)** ✅
   - 多层检索策略 (知识库 → 网络搜索 → 实时操作)
   - 自动降级机制
   - 置信度评估
   - 完整来源标注

2. **知识库管理** ✅
   - 文档CRUD操作
   - 自动去重 (基于URL和内容哈希)
   - 文档过期管理
   - 批量操作支持

3. **智能爬虫** ✅
   - 异步网页爬取 (Crawl4AI)
   - 递归链接跟随
   - 增量更新
   - 错误处理和重试机制

4. **检索引擎** ✅
   - 中文分词和关键词提取 (jieba)
   - 向量检索 (Xinference embedding)
   - Rerank重排序 (Xinference rerank)
   - 多维度相关度计算
   - 智能摘要生成

5. **向量检索** ✅
   - Xinference集成 (embedding + rerank)
   - Qdrant向量数据库
   - 混合检索 (关键词 + 向量)
   - Fallback机制

### 待实现功能

- [ ] 网络搜索服务
- [ ] Playwright MCP自动化
- [ ] LLM答案生成
- [ ] 定时任务调度
- [ ] 监控和日志系统
- [ ] 管理后台API

---

## 快速开始

### 1. 环境要求

- Python 3.11+
- Docker & Docker Compose
- Poetry (Python包管理器)

### 2. 安装依赖

```bash
# 安装Poetry (如果还没安装)
curl -sSL https://install.python-poetry.org | python3 -

# 安装项目依赖
poetry install

# 或使用pip
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，填入必要的配置
# 特别是OPENAI_API_KEY
```

### 4. 启动基础设施

```bash
# 启动PostgreSQL, Redis, Qdrant
docker-compose up -d

# 等待服务启动完成
docker-compose ps
```

### 5. 运行应用

```bash
# 使用Poetry
poetry run python -m app.main

# 或直接使用Python
python -m app.main

# 或使用uvicorn
uvicorn app.main:app --reload
```

### 6. 访问API

- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

---

## 使用示例

### Python示例

```python
import asyncio
import httpx

async def ask_question():
    """使用Query Agent进行智能问答"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/query/answer",
            json={
                "query": "如何申请奖学金",
                "user_id": "user123"
            }
        )
        
        answer = response.json()
        print(f"答案: {answer['content']}")
        print(f"置信度: {answer['confidence']:.2f}")
        print(f"检索方式: {answer['retrieval_method']}")
        
        # 打印来源
        for i, source in enumerate(answer['sources'], 1):
            print(f"\n来源{i}: {source['title']}")
            print(f"  URL: {source['url']}")
            print(f"  相关度: {source['relevance']:.2f}")

asyncio.run(ask_question())
```

### cURL示例

```bash
# 智能问答
curl -X POST "http://localhost:8000/api/query/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何选课",
    "user_id": "user123"
  }'

# 文档检索
curl -X POST "http://localhost:8000/api/retrieval/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "选课系统",
    "top_k": 5,
    "use_vector": true,
    "use_rerank": true
  }'

# 查询分析
curl -X GET "http://localhost:8000/api/retrieval/analyze?query=计算机学院的选课时间"
```

### 完整示例

运行完整的示例脚本:

```bash
python examples/query_agent_example.py
```

查看更多API使用示例: [API_USAGE.md](API_USAGE.md)

---

## 项目结构

```
campus-knowledge-agent/
├── app/                      # 应用主目录
│   ├── __init__.py
│   ├── main.py              # FastAPI应用入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── redis_client.py      # Redis客户端
│   ├── qdrant_client.py     # Qdrant客户端
│   ├── models/              # 数据模型 (待创建)
│   ├── services/            # 业务逻辑 (待创建)
│   ├── api/                 # API路由 (待创建)
│   └── utils/               # 工具函数 (待创建)
├── tests/                   # 测试目录
├── alembic/                 # 数据库迁移 (待创建)
├── logs/                    # 日志目录
├── .kiro/                   # Kiro规范文档
│   └── specs/
│       └── campus-knowledge-agent/
│           ├── requirements.md
│           ├── design.md
│           └── tasks.md
├── docker-compose.yml       # Docker编排配置
├── pyproject.toml          # Poetry配置
├── .env.example            # 环境变量模板
├── .gitignore
└── README.md
```

## 开发指南

### 运行测试

```bash
# 运行所有测试
poetry run pytest

# 运行特定测试文件
poetry run pytest tests/test_database.py

# 运行测试并生成覆盖率报告
poetry run pytest --cov=app --cov-report=html
```

### 代码质量检查

```bash
# 使用Ruff进行代码检查
poetry run ruff check app/

# 使用Black格式化代码
poetry run black app/

# 类型检查
poetry run mypy app/
```

### 数据库迁移

```bash
# 创建迁移
poetry run alembic revision --autogenerate -m "描述"

# 应用迁移
poetry run alembic upgrade head

# 回滚迁移
poetry run alembic downgrade -1
```

## 部署

详见 `.kiro/specs/campus-knowledge-agent/design.md` 中的部署架构章节。

## 文档

- [需求文档](.kiro/specs/campus-knowledge-agent/requirements.md)
- [设计文档](.kiro/specs/campus-knowledge-agent/design.md)
- [任务列表](.kiro/specs/campus-knowledge-agent/tasks.md)

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
