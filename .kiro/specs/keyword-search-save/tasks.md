# 关键词检索结果保存功能 - 任务列表

## 任务概览
- [ ] 1. 后端API开发
  - [ ] 1.1 添加保存单个结果API
  - [ ] 1.2 添加批量保存API
  - [ ] 1.3 添加URL存在性检查API
  - [ ] 1.4 扩展KnowledgeBaseService
- [ ] 2. 前端UI开发
  - [ ] 2.1 添加API客户端方法
  - [ ] 2.2 修改搜索结果卡片UI
  - [ ] 2.3 添加批量保存功能
  - [ ] 2.4 添加URL存在性检查
- [ ] 3. 测试与优化
  - [ ] 3.1 后端单元测试
  - [ ] 3.2 前端功能测试
  - [ ] 3.3 性能优化

---

## 详细任务

### 1. 后端API开发

#### 1.1 添加保存单个结果API
**文件**: `app/api/query_agent.py`

添加请求/响应模型：
```python
class SaveSearchResultRequest(BaseModel):
    title: str = Field(..., description="搜索结果标题")
    url: str = Field(..., description="搜索结果URL")
    snippet: str = Field(..., description="搜索结果摘要")
    domain: Optional[str] = Field(None, description="域名")

class SaveSearchResultResponse(BaseModel):
    success: bool
    message: str
    document_id: Optional[int] = None
    already_exists: bool = False
```

添加API端点：
```python
@router.post("/save-search-result", response_model=SaveSearchResultResponse)
async def save_search_result(
    request: SaveSearchResultRequest,
    db: Session = Depends(get_db)
):
    # 实现保存逻辑
    pass
```

#### 1.2 添加批量保存API
**文件**: `app/api/query_agent.py`

添加请求/响应模型：
```python
class BatchSaveSearchResultsRequest(BaseModel):
    results: List[SaveSearchResultRequest]

class BatchSaveSearchResultsResponse(BaseModel):
    success: bool
    total: int
    saved: int
    skipped: int
    failed: int
    errors: List[str]
    document_ids: List[int]
```

添加API端点：
```python
@router.post("/batch-save-search-results", response_model=BatchSaveSearchResultsResponse)
async def batch_save_search_results(
    request: BatchSaveSearchResultsRequest,
    db: Session = Depends(get_db)
):
    # 实现批量保存逻辑
    pass
```

#### 1.3 添加URL存在性检查API
**文件**: `app/api/query_agent.py`

添加响应模型：
```python
class CheckUrlsExistResponse(BaseModel):
    exists: Dict[str, bool]
    document_ids: Dict[str, Optional[int]]
```

添加API端点：
```python
@router.get("/check-urls-exist", response_model=CheckUrlsExistResponse)
async def check_urls_exist(
    urls: str = QueryParam(..., description="逗号分隔的URL列表"),
    db: Session = Depends(get_db)
):
    # 实现URL检查逻辑
    pass
```

#### 1.4 扩展KnowledgeBaseService
**文件**: `app/services/knowledge_base.py`

添加方法：
```python
def get_document_by_url(self, url: str) -> Optional[PolicyDocument]:
    """根据URL查询文档"""
    return self.db.query(PolicyDocument).filter(
        PolicyDocument.source_url == url
    ).first()

def check_urls_exist(self, urls: List[str]) -> Dict[str, Optional[int]]:
    """批量检查URL是否存在"""
    docs = self.db.query(PolicyDocument).filter(
        PolicyDocument.source_url.in_(urls)
    ).all()
    
    result = {url: None for url in urls}
    for doc in docs:
        result[doc.source_url] = doc.id
    
    return result
```

### 2. 前端UI开发

#### 2.1 添加API客户端方法
**文件**: `frontend/src/api/query.ts`

添加API方法：
```typescript
export function saveSearchResult(data: {
  title: string
  url: string
  snippet: string
  domain?: string
}) {
  return request.post('/api/query/save-search-result', data)
}

export function batchSaveSearchResults(results: Array<{
  title: string
  url: string
  snippet: string
  domain?: string
}>) {
  return request.post('/api/query/batch-save-search-results', { results })
}

export function checkUrlsExist(urls: string[]) {
  return request.get('/api/query/check-urls-exist', {
    params: { urls: urls.join(',') }
  })
}
```

#### 2.2 修改搜索结果卡片UI
**文件**: `frontend/src/views/query/index.vue`

1. 为搜索结果添加状态字段：
```typescript
interface SearchResult {
  title: string
  url: string
  snippet: string
  score: number
  domain?: string
  saved?: boolean
  saving?: boolean
  documentId?: number
}
```

2. 在结果卡片中添加保存按钮
3. 实现保存单个结果的方法
4. 添加查看文档的链接

#### 2.3 添加批量保存功能
**文件**: `frontend/src/views/query/index.vue`

1. 在搜索结果列表顶部添加"全部保存"按钮
2. 实现批量保存方法
3. 显示保存进度
4. 显示保存统计信息

#### 2.4 添加URL存在性检查
**文件**: `frontend/src/views/query/index.vue`

1. 在搜索结果加载后自动检查URL
2. 更新结果的保存状态
3. 禁用已保存结果的保存按钮

### 3. 测试与优化

#### 3.1 后端单元测试
**文件**: `tests/test_keyword_search_save.py`

测试内容：
- 测试保存单个结果
- 测试批量保存
- 测试URL去重
- 测试错误处理

#### 3.2 前端功能测试
手动测试：
- 测试保存按钮功能
- 测试批量保存功能
- 测试状态更新
- 测试错误提示

#### 3.3 性能优化
- 优化批量保存的数据库操作
- 添加前端防抖
- 优化URL检查的查询性能
