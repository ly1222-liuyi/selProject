# 关键词检索结果保存功能 - 设计文档

## 1. 系统架构

### 1.1 组件交互图
```
┌─────────────┐      ┌──────────────┐      ┌─────────────────┐
│   前端UI    │─────▶│  后端API     │─────▶│  知识库服务     │
│ (Vue组件)   │◀─────│ (FastAPI)    │◀─────│ (KnowledgeBase) │
└─────────────┘      └──────────────┘      └─────────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  PostgreSQL  │
                     │  (文档存储)  │
                     └──────────────┘
```

## 2. 后端设计

### 2.1 新增API端点

#### POST /api/query/save-search-result
保存单个搜索结果到知识库

**请求体**:
```python
class SaveSearchResultRequest(BaseModel):
    title: str = Field(..., description="搜索结果标题")
    url: str = Field(..., description="搜索结果URL")
    snippet: str = Field(..., description="搜索结果摘要")
    domain: Optional[str] = Field(None, description="域名")
```

**响应**:
```python
class SaveSearchResultResponse(BaseModel):
    success: bool
    message: str
    document_id: Optional[int] = None
    already_exists: bool = False
```

**实现逻辑**:
```python
@router.post("/save-search-result", response_model=SaveSearchResultResponse)
async def save_search_result(
    request: SaveSearchResultRequest,
    db: Session = Depends(get_db)
):
    kb_service = KnowledgeBaseService(db)
    
    # 1. 检查URL是否已存在
    existing_doc = kb_service.get_document_by_url(request.url)
    if existing_doc:
        return SaveSearchResultResponse(
            success=True,
            message="该URL已存在于知识库中",
            document_id=existing_doc.id,
            already_exists=True
        )
    
    # 2. 创建文档
    doc_create = PolicyDocumentCreate(
        title=request.title,
        content=request.snippet,
        source_url=request.url,
        source_department=request.domain or "网络搜索",
        source_type='web_search',
        knowledge_base_id='default',
        publish_date=None
    )
    
    # 3. 保存到数据库
    doc = kb_service.save_document(doc_create)
    
    return SaveSearchResultResponse(
        success=True,
        message="保存成功",
        document_id=doc.id,
        already_exists=False
    )
```

#### POST /api/query/batch-save-search-results
批量保存搜索结果

**请求体**:
```python
class BatchSaveSearchResultsRequest(BaseModel):
    results: List[SaveSearchResultRequest]
```

**响应**:
```python
class BatchSaveSearchResultsResponse(BaseModel):
    success: bool
    total: int
    saved: int
    skipped: int
    failed: int
    errors: List[str]
    document_ids: List[int]
```

#### GET /api/query/check-urls-exist
检查URL列表是否已存在于知识库

**查询参数**:
- urls: List[str] - URL列表（逗号分隔）

**响应**:
```python
class CheckUrlsExistResponse(BaseModel):
    exists: Dict[str, bool]  # {url: exists}
    document_ids: Dict[str, int]  # {url: document_id}
```

### 2.2 服务层扩展

在 `KnowledgeBaseService` 中添加方法：

```python
def get_document_by_url(self, url: str) -> Optional[PolicyDocument]:
    """根据URL查询文档"""
    return self.db.query(PolicyDocument).filter(
        PolicyDocument.source_url == url
    ).first()

def check_urls_exist(self, urls: List[str]) -> Dict[str, Optional[int]]:
    """批量检查URL是否存在，返回 {url: document_id}"""
    docs = self.db.query(PolicyDocument).filter(
        PolicyDocument.source_url.in_(urls)
    ).all()
    
    result = {url: None for url in urls}
    for doc in docs:
        result[doc.source_url] = doc.id
    
    return result
```

## 3. 前端设计

### 3.1 API客户端

在 `frontend/src/api/query.ts` 中添加：

```typescript
// 保存单个搜索结果
export function saveSearchResult(data: {
  title: string
  url: string
  snippet: string
  domain?: string
}) {
  return request.post('/api/query/save-search-result', data)
}

// 批量保存搜索结果
export function batchSaveSearchResults(results: Array<{
  title: string
  url: string
  snippet: string
  domain?: string
}>) {
  return request.post('/api/query/batch-save-search-results', { results })
}

// 检查URL是否存在
export function checkUrlsExist(urls: string[]) {
  return request.get('/api/query/check-urls-exist', {
    params: { urls: urls.join(',') }
  })
}
```

### 3.2 UI组件修改

#### 搜索结果卡片
在 `frontend/src/views/query/index.vue` 中修改搜索结果卡片：

```vue
<template>
  <!-- 搜索结果卡片 -->
  <div class="search-result-card">
    <div class="result-header">
      <h3>{{ result.title }}</h3>
      <div class="result-actions">
        <!-- 保存按钮 -->
        <el-button
          v-if="!result.saved && !result.saving"
          type="primary"
          size="small"
          @click="saveResult(result)"
        >
          <el-icon><DocumentAdd /></el-icon>
          保存到知识库
        </el-button>
        
        <!-- 保存中 -->
        <el-button
          v-if="result.saving"
          type="primary"
          size="small"
          loading
          disabled
        >
          保存中...
        </el-button>
        
        <!-- 已保存 -->
        <el-button
          v-if="result.saved"
          type="success"
          size="small"
          disabled
        >
          <el-icon><CircleCheck /></el-icon>
          已保存
        </el-button>
        
        <!-- 查看文档链接 -->
        <el-button
          v-if="result.saved && result.documentId"
          type="primary"
          size="small"
          text
          @click="viewDocument(result.documentId)"
        >
          查看文档
        </el-button>
      </div>
    </div>
    
    <p class="result-snippet">{{ result.snippet }}</p>
    <div class="result-meta">
      <span class="result-url">{{ result.url }}</span>
      <span class="result-domain">{{ result.domain }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { saveSearchResult } from '@/api/query'

// 保存单个结果
const saveResult = async (result: any) => {
  result.saving = true
  try {
    const response = await saveSearchResult({
      title: result.title,
      url: result.url,
      snippet: result.snippet,
      domain: result.domain
    })
    
    if (response.data.success) {
      result.saved = true
      result.documentId = response.data.document_id
      
      if (response.data.already_exists) {
        ElMessage.info('该内容已存在于知识库中')
      } else {
        ElMessage.success('保存成功')
      }
    }
  } catch (error) {
    ElMessage.error('保存失败: ' + error.message)
  } finally {
    result.saving = false
  }
}

// 查看文档
const viewDocument = (documentId: number) => {
  // 跳转到知识库管理页面并定位到该文档
  router.push({
    path: '/knowledge',
    query: { documentId }
  })
}
</script>
```

#### 批量保存按钮
在搜索结果列表顶部添加：

```vue
<template>
  <div class="search-results-header">
    <div class="results-info">
      找到 {{ searchResults.length }} 个结果
    </div>
    
    <div class="batch-actions">
      <el-button
        type="primary"
        :loading="batchSaving"
        :disabled="allSaved"
        @click="batchSaveAll"
      >
        <el-icon><FolderAdd /></el-icon>
        全部保存到知识库
        <span v-if="saveProgress.total > 0">
          ({{ saveProgress.saved }}/{{ saveProgress.total }})
        </span>
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { batchSaveSearchResults } from '@/api/query'

const batchSaving = ref(false)
const saveProgress = ref({ saved: 0, total: 0 })

const allSaved = computed(() => {
  return searchResults.value.every(r => r.saved)
})

const batchSaveAll = async () => {
  const unsavedResults = searchResults.value.filter(r => !r.saved)
  
  if (unsavedResults.length === 0) {
    ElMessage.info('所有结果已保存')
    return
  }
  
  batchSaving.value = true
  saveProgress.value = { saved: 0, total: unsavedResults.length }
  
  try {
    const response = await batchSaveSearchResults(
      unsavedResults.map(r => ({
        title: r.title,
        url: r.url,
        snippet: r.snippet,
        domain: r.domain
      }))
    )
    
    if (response.data.success) {
      // 更新保存状态
      unsavedResults.forEach((result, index) => {
        result.saved = true
        result.documentId = response.data.document_ids[index]
      })
      
      ElMessage.success(
        `保存完成：成功 ${response.data.saved} 个，跳过 ${response.data.skipped} 个`
      )
    }
  } catch (error) {
    ElMessage.error('批量保存失败: ' + error.message)
  } finally {
    batchSaving.value = false
  }
}
</script>
```

### 3.3 状态管理

为搜索结果添加状态字段：

```typescript
interface SearchResult {
  title: string
  url: string
  snippet: string
  score: number
  domain?: string
  // 新增状态字段
  saved?: boolean      // 是否已保存
  saving?: boolean     // 是否正在保存
  documentId?: number  // 保存后的文档ID
}
```

### 3.4 初始化检查

搜索结果加载后，自动检查哪些URL已存在：

```typescript
const checkExistingUrls = async () => {
  const urls = searchResults.value.map(r => r.url)
  
  try {
    const response = await checkUrlsExist(urls)
    const exists = response.data.exists
    const documentIds = response.data.document_ids
    
    searchResults.value.forEach(result => {
      if (exists[result.url]) {
        result.saved = true
        result.documentId = documentIds[result.url]
      }
    })
  } catch (error) {
    console.error('检查URL失败:', error)
  }
}

// 在搜索完成后调用
watch(searchResults, () => {
  if (searchResults.value.length > 0) {
    checkExistingUrls()
  }
})
```

## 4. 数据库设计

### 4.1 文档表字段映射

保存搜索结果时的字段映射：

| 搜索结果字段 | 数据库字段 | 说明 |
|------------|-----------|------|
| title | title | 搜索结果标题 |
| snippet | content | 搜索结果摘要 |
| url | source_url | 原始URL |
| domain | source_department | 域名 |
| - | source_type | 固定为 'web_search' |
| - | knowledge_base_id | 固定为 'default' |
| - | publish_date | NULL |
| - | crawl_date | 当前时间 |

### 4.2 索引优化

为提高查询性能，确保 `source_url` 字段有索引：

```sql
CREATE INDEX IF NOT EXISTS idx_policy_documents_source_url 
ON policy_documents(source_url);
```

## 5. 错误处理

### 5.1 后端错误
- URL格式无效 → 400 Bad Request
- 数据库连接失败 → 500 Internal Server Error
- 保存失败 → 返回详细错误信息

### 5.2 前端错误
- 网络请求失败 → 显示错误提示，允许重试
- 部分保存失败 → 显示成功和失败的统计
- 重复保存 → 友好提示已存在

## 6. 性能优化

### 6.1 批量操作
- 使用批量插入减少数据库往返
- 并发处理多个保存请求
- 使用事务确保数据一致性

### 6.2 前端优化
- 防抖处理避免重复点击
- 乐观更新UI（先更新状态，再发送请求）
- 使用虚拟滚动处理大量结果

## 7. 测试计划

### 7.1 单元测试
- 测试保存单个结果
- 测试批量保存
- 测试URL去重逻辑
- 测试错误处理

### 7.2 集成测试
- 测试完整的保存流程
- 测试前后端交互
- 测试数据库操作

### 7.3 UI测试
- 测试按钮状态变化
- 测试保存进度显示
- 测试错误提示
