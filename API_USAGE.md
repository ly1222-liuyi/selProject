# API使用文档

---

## 配置说明

### LLM配置

系统支持多种LLM API接口格式，可通过环境变量配置：

**通用配置**:
```bash
LLM_PROVIDER=openai  # 可选: openai, ollama, xinference, custom
LLM_ENABLED=true     # 是否启用LLM生成答案
LLM_TEMPERATURE=0.7  # 温度参数（0-1）
LLM_MAX_TOKENS=1000  # 最大token数
```

**OpenAI配置**:
```bash
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=gpt-3.5-turbo
```

**Ollama配置**:
```bash
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

**Xinference配置**:
```bash
XINFERENCE_BASE_URL=http://localhost:9997
XINFERENCE_LLM_MODEL=qwen2-instruct
XINFERENCE_API_KEY=  # 可选
```

**说明**:
- 当`LLM_ENABLED=true`时，系统会使用LLM生成更自然的答案
- 当`LLM_ENABLED=false`或LLM调用失败时，系统会降级到简单模板格式化
- 支持OpenAI兼容的API接口（如Azure OpenAI、本地部署的模型等）
- Ollama适合本地部署开源模型
- Xinference支持多种开源模型的统一接口

---

## 网络搜索服务配置

### 支持的搜索引擎

系统支持两种网络搜索引擎：

1. **SearXNG** (推荐用于私有部署)
   - 开源元搜索引擎
   - 聚合多个搜索引擎结果
   - 保护隐私，无需API密钥
   
2. **Tavily** (推荐用于生产环境)
   - AI搜索API
   - 专为AI应用优化
   - 需要API密钥

### 环境变量配置

```bash
# 网络搜索配置
WEB_SEARCH_PROVIDER=searxng  # searxng 或 tavily
WEB_SEARCH_ENABLED=true      # 是否启用网络搜索
WEB_SEARCH_MAX_RESULTS=10    # 最大搜索结果数

# SearXNG配置
SEARXNG_BASE_URL=http://localhost:8080
SEARXNG_LANGUAGE=zh          # 搜索语言

# Tavily配置
TAVILY_API_KEY=your-api-key
TAVILY_SEARCH_DEPTH=basic    # basic 或 advanced
```

### 配置说明

- `WEB_SEARCH_PROVIDER`: 选择搜索引擎提供商
- `WEB_SEARCH_ENABLED`: 启用/禁用网络搜索功能
- `WEB_SEARCH_MAX_RESULTS`: 限制返回的搜索结果数量
- `SEARXNG_BASE_URL`: SearXNG服务地址
- `SEARXNG_LANGUAGE`: 搜索语言（zh/en等）
- `TAVILY_API_KEY`: Tavily API密钥
- `TAVILY_SEARCH_DEPTH`: 搜索深度（basic更快，advanced更全面）

### 部署SearXNG

使用Docker快速部署SearXNG：

```bash
docker run -d \
  --name searxng \
  -p 8080:8080 \
  -v "${PWD}/searxng:/etc/searxng" \
  searxng/searxng:latest
```

---

## Query Agent API

### 1. 智能问答接口

**端点**: `POST /api/query/answer`

**描述**: 使用多层检索策略回答用户查询，支持LLM生成自然语言答案

**检索策略**:
1. **第一层**: 知识库检索（向量检索+rerank）
   - 使用Xinference embedding模型生成查询向量
   - 从Qdrant向量数据库检索相关文档
   - 使用rerank模型重排序
   - 如果最高分数 >= 相关度阈值，返回答案
2. **第二层**: 网络搜索（如果知识库无满意结果）
   - 使用SearXNG或Tavily搜索引擎
   - 搜索最新的网络信息
   - 如果找到结果，返回答案
3. **第三层**: Playwright自动化（如果网络搜索无结果）
   - 使用Playwright MCP进行实时网页操作
   - 提取动态内容
   - 返回操作结果

**答案生成**:
- 如果启用LLM：使用LLM基于检索结果生成自然语言答案
- 如果未启用LLM或LLM失败：使用简单模板格式化答案

**请求体**:
```json
{
  "query": "如何申请奖学金",
  "user_id": "user123"
}
```

**参数说明**:
- `query` (必需): 用户查询
- `user_id` (可选): 用户ID，用于日志记录

**响应示例**:
```json
{
  "content": "关于"如何申请奖学金"的信息：\n\n奖学金申请流程如下：1. 登录学生系统...\n\n来源：奖学金管理办法\n部门：学工处",
  "sources": [
    {
      "type": "document",
      "title": "奖学金管理办法",
      "url": "https://example.com/scholarship",
      "snippet": "奖学金申请流程...",
      "relevance": 0.92
    }
  ],
  "confidence": 0.85,
  "retrieval_method": "knowledge_base",
  "query": "如何申请奖学金",
  "timestamp": "2024-01-15T10:30:00"
}
```

**字段说明**:
- `content`: 答案内容（格式化的文本）
- `sources`: 信息来源列表
  - `type`: 来源类型（document/web/live_operation）
  - `title`: 来源标题
  - `url`: 来源URL
  - `snippet`: 来源摘要
  - `relevance`: 相关度分数
- `confidence`: 答案置信度（0-1）
- `retrieval_method`: 使用的检索方法
  - `knowledge_base`: 知识库检索
  - `web_search`: 网络搜索
  - `playwright`: Playwright自动化
  - `none`: 无法找到答案
- `query`: 原始查询
- `timestamp`: 时间戳

**网络搜索示例响应**:
```json
{
  "content": "根据网络搜索结果，关于"最新疫情政策"的信息如下：\n\n1. 教育部最新通知\n   根据最新规定...\n\n2. 学校防疫措施\n   学校采取以下措施...",
  "sources": [
    {
      "type": "web",
      "title": "教育部最新通知",
      "url": "https://example.com/news1",
      "snippet": "根据最新规定...",
      "relevance": 0.85
    },
    {
      "type": "web",
      "title": "学校防疫措施",
      "url": "https://school.edu.cn/news2",
      "snippet": "学校采取以下措施...",
      "relevance": 0.78
    }
  ],
  "confidence": 0.7,
  "retrieval_method": "web_search",
  "query": "最新疫情政策",
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 2. 格式化答案接口

**端点**: `GET /api/query/format`

**描述**: 获取包含完整元信息的格式化答案（用于测试）

**请求参数**:
- `query` (必需): 查询字符串

**示例**: `GET /api/query/format?query=如何选课`

**响应示例**:
```json
{
  "query": "如何选课",
  "formatted_answer": "【回答】\n关于"如何选课"的信息：\n\n...\n\n【信息来源】\n1. 选课系统使用指南\n   类型: document\n   链接: https://example.com/doc1\n   摘要: 本文档详细介绍...\n\n【检索方式】knowledge_base\n【置信度】0.85\n【时间】2024-01-15 10:30:00\n",
  "confidence": 0.85,
  "retrieval_method": "knowledge_base"
}
```

---

## 检索API

### 1. 文档检索接口

**端点**: `POST /api/retrieval/search`

**描述**: 支持关键词检索和向量检索（带rerank重排序）

**请求体**:
```json
{
  "query": "如何选课",
  "top_k": 5,
  "use_vector": true,
  "use_rerank": true,
  "filter_expired": true
}
```

**参数说明**:
- `query` (必需): 查询字符串
- `top_k` (可选): 返回结果数量，默认5，范围1-50
- `use_vector` (可选): 是否使用向量检索，默认true
- `use_rerank` (可选): 是否使用rerank重排序，默认true
- `filter_expired` (可选): 是否过滤过期文档，默认true

**响应示例**:
```json
{
  "query": "如何选课",
  "results": [
    {
      "title": "选课系统使用指南",
      "url": "https://example.com/doc1",
      "snippet": "本文档详细介绍选课系统的使用方法...",
      "score": 0.95,
      "department": "教务处",
      "publish_date": "2024-01-15T00:00:00",
      "reranked": true
    }
  ],
  "total": 5,
  "use_vector": true,
  "use_rerank": true
}
```

**检索流程**:
1. 如果启用向量检索：
   - 使用Xinference生成查询向量
   - 从Qdrant进行向量检索（初筛top 20）
   - 如果启用rerank，使用Xinference rerank模型重排序
   - 返回top K结果
2. 如果不启用向量检索：
   - 使用关键词匹配检索
   - 按相关度分数排序
   - 返回top K结果

---

### 2. 查询分析接口

**端点**: `GET /api/retrieval/analyze`

**描述**: 分析查询并提取关键词、实体、意图等信息

**请求参数**:
- `query` (必需): 查询字符串

**示例**: `GET /api/retrieval/analyze?query=计算机学院的选课时间`

**响应示例**:
```json
{
  "original_query": "计算机学院的选课时间",
  "keywords": ["计算机学院", "选课", "时间"],
  "entities": [
    {
      "type": "college",
      "value": "计算机学院"
    }
  ],
  "intent": "course",
  "department": "教务处"
}
```

---

### 3. 单文档向量索引接口

**端点**: `POST /api/retrieval/index-document/{document_id}`

**描述**: 为单个文档生成向量索引

**路径参数**:
- `document_id` (必需): 文档UUID

**示例**: `POST /api/retrieval/index-document/123e4567-e89b-12d3-a456-426614174000`

**响应示例**:
```json
{
  "message": "向量索引生成成功",
  "document_id": "123e4567-e89b-12d3-a456-426614174000"
}
```

---

### 4. 批量向量索引接口

**端点**: `POST /api/retrieval/batch-index`

**描述**: 批量为文档生成向量索引

**请求参数**:
- `limit` (可选): 批量处理数量，默认100，范围1-1000

**示例**: `POST /api/retrieval/batch-index?limit=50`

**响应示例**:
```json
{
  "message": "批量索引完成",
  "stats": {
    "success": 48,
    "failed": 2
  },
  "total_processed": 50
}
```

---

## Xinference配置

### 环境变量配置

在`.env`文件中配置Xinference相关参数：

```bash
# Xinference配置
XINFERENCE_BASE_URL=http://localhost:9997
XINFERENCE_EMBEDDING_MODEL=bge-large-zh-v1.5
XINFERENCE_RERANK_MODEL=bge-reranker-large
XINFERENCE_API_KEY=

# 向量检索配置
VECTOR_SEARCH_ENABLED=true
VECTOR_TOP_K=20
RERANK_TOP_K=5
```

### 配置说明

- `XINFERENCE_BASE_URL`: Xinference服务地址
- `XINFERENCE_EMBEDDING_MODEL`: Embedding模型名称（推荐：bge-large-zh-v1.5）
- `XINFERENCE_RERANK_MODEL`: Rerank模型名称（推荐：bge-reranker-large）
- `XINFERENCE_API_KEY`: API密钥（如果Xinference需要认证）
- `VECTOR_SEARCH_ENABLED`: 是否启用向量检索
- `VECTOR_TOP_K`: 向量检索初筛数量
- `RERANK_TOP_K`: Rerank后返回数量

---

## 网络搜索API

### 直接搜索接口

**端点**: `POST /api/web-search/search`

**描述**: 直接调用网络搜索服务（不经过Query Agent）

**请求体**:
```json
{
  "query": "最新疫情政策",
  "max_results": 10,
  "language": "zh"
}
```

**参数说明**:
- `query` (必需): 搜索查询
- `max_results` (可选): 最大结果数，默认10
- `language` (可选): 搜索语言，默认zh

**响应示例**:
```json
{
  "query": "最新疫情政策",
  "provider": "searxng",
  "results": [
    {
      "title": "教育部最新通知",
      "url": "https://example.com/news1",
      "snippet": "根据最新规定...",
      "score": 0.95,
      "domain": "example.com"
    }
  ],
  "total": 10
}
```

### 过滤搜索结果

**端点**: `POST /api/web-search/filter`

**描述**: 对搜索结果进行过滤

**请求体**:
```json
{
  "query": "最新疫情政策",
  "min_score": 0.6,
  "domains": ["edu.cn", "gov.cn"]
}
```

**参数说明**:
- `query` (必需): 搜索查询
- `min_score` (可选): 最小分数阈值
- `domains` (可选): 允许的域名列表

**响应示例**:
```json
{
  "query": "最新疫情政策",
  "filtered_results": [
    {
      "title": "学校防疫措施",
      "url": "https://school.edu.cn/news",
      "snippet": "学校采取以下措施...",
      "score": 0.85,
      "domain": "school.edu.cn"
    }
  ],
  "total": 5,
  "original_total": 10
}
```

---

## 使用示例

### Python示例

```python
import httpx

# 1. 智能问答
async def ask_question():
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
        print(f"来源数量: {len(answer['sources'])}")

# 2. 文档检索
async def search_documents():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/retrieval/search",
            json={
                "query": "如何申请奖学金",
                "top_k": 5,
                "use_vector": True,
                "use_rerank": True
            }
        )
        results = response.json()
        print(f"找到 {results['total']} 个结果")
        for item in results['results']:
            print(f"- {item['title']} (分数: {item['score']:.2f})")

# 3. 查询分析
async def analyze_query():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8000/api/retrieval/analyze",
            params={"query": "计算机学院的选课时间"}
        )
        analysis = response.json()
        print(f"关键词: {analysis['keywords']}")
        print(f"意图: {analysis['intent']}")
        print(f"部门: {analysis['department']}")

# 4. 网络搜索
async def web_search():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/web-search/search",
            json={
                "query": "最新疫情政策",
                "max_results": 10,
                "language": "zh"
            }
        )
        results = response.json()
        print(f"找到 {results['total']} 个网络搜索结果")
        for item in results['results']:
            print(f"- {item['title']} (分数: {item['score']:.2f})")
            print(f"  域名: {item['domain']}")

# 5. 过滤搜索结果
async def filter_search():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/web-search/filter",
            json={
                "query": "最新疫情政策",
                "min_score": 0.6,
                "domains": ["edu.cn", "gov.cn"]
            }
        )
        results = response.json()
        print(f"过滤后: {results['total']} 个结果（原始: {results['original_total']}）")
```

### cURL示例

```bash
# 1. 智能问答
curl -X POST "http://localhost:8000/api/query/answer" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何申请奖学金",
    "user_id": "user123"
  }'

# 2. 格式化答案
curl -X GET "http://localhost:8000/api/query/format?query=如何选课"

# 3. 文档检索
curl -X POST "http://localhost:8000/api/retrieval/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何选课",
    "top_k": 5,
    "use_vector": true,
    "use_rerank": true
  }'

# 2. 查询分析
curl -X GET "http://localhost:8000/api/retrieval/analyze?query=计算机学院的选课时间"

# 3. 批量索引
curl -X POST "http://localhost:8000/api/retrieval/batch-index?limit=100"

# 4. 网络搜索
curl -X POST "http://localhost:8000/api/web-search/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "最新疫情政策",
    "max_results": 10,
    "language": "zh"
  }'

# 5. 过滤搜索结果
curl -X POST "http://localhost:8000/api/web-search/filter" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "最新疫情政策",
    "min_score": 0.6,
    "domains": ["edu.cn", "gov.cn"]
  }'
```

---

## 注意事项

### 向量检索

1. **Xinference服务**: 确保Xinference服务已启动并可访问
2. **模型加载**: 首次使用时，Xinference会自动下载模型，可能需要一些时间
3. **性能优化**: 
   - 向量检索比关键词检索慢，但准确度更高
   - Rerank会进一步提升准确度，但会增加延迟
   - 可以根据场景调整`vector_top_k`和`rerank_top_k`参数
4. **Fallback机制**: 如果向量检索失败，系统会自动降级到关键词检索
5. **批量索引**: 建议在爬取新文档后定期执行批量索引

### 网络搜索

1. **搜索引擎选择**:
   - SearXNG: 适合私有部署，无需API密钥，但需要自行部署服务
   - Tavily: 适合生产环境，需要API密钥，但服务稳定可靠

2. **性能考虑**:
   - 网络搜索比知识库检索慢（通常需要1-3秒）
   - 建议设置合理的超时时间（默认30秒）
   - 可以通过缓存减少重复搜索

3. **结果质量**:
   - SearXNG聚合多个搜索引擎，结果更全面
   - Tavily专为AI优化，结果更相关
   - 可以通过域名过滤提高结果质量

4. **隐私保护**:
   - SearXNG不记录用户搜索历史
   - Tavily会记录API调用，注意隐私政策

5. **错误处理**:
   - 如果网络搜索失败，系统会自动降级到Playwright
   - 建议监控搜索失败率，及时调整配置

---

## API文档

启动应用后，访问以下地址查看完整API文档：

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
