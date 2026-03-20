# Design Document

## Overview

知识库详情页面是一个单页面应用视图，用于管理单个知识库的所有内容。页面采用顶部导航布局，包含知识库信息展示和三个功能标签页（文档、召回测试、设置）。

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Header Section                            │
│  ┌──────┐  ┌────────────┐  ┌─────────────────────────────┐  │
│  │ ← 返回│  │ 知识库名称  │  │ 文档 | 召回测试 | 设置      │  │
│  └──────┘  │ 描述 · N文档 │  └─────────────────────────────┘  │
│            └────────────┘                                    │
├─────────────────────────────────────────────────────────────┤
│                    Content Area                              │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                                                      │    │
│  │   Tab Content (Documents / Recall Test / Settings)   │    │
│  │                                                      │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈

- 前端框架: Vue 3 + TypeScript
- UI组件库: Element Plus
- 路由: Vue Router
- 状态管理: Composition API (ref/reactive)
- HTTP客户端: Axios

## Components and Interfaces

### 前端组件结构

```
frontend/src/views/knowledge/
├── index.vue              # 知识库列表页（已存在）
└── detail.vue             # 知识库详情页（新增）

frontend/src/api/
└── knowledgeBase.ts       # API接口定义（扩展）
```

### 路由配置

```typescript
// frontend/src/router/index.ts
{
  path: 'knowledge/:id',
  name: 'KnowledgeDetail',
  component: () => import('@/views/knowledge/detail.vue'),
  meta: { title: '知识库详情', icon: 'Reading' }
}
```

### API接口定义

```typescript
// frontend/src/api/knowledgeBase.ts

// 文档列表接口
interface DocumentListParams {
  page?: number
  page_size?: number
  keyword?: string
}

interface DocumentItem {
  id: string
  title: string
  word_count: number
  source_type: string
  created_at: string
  status: string
}

interface DocumentListResponse {
  items: DocumentItem[]
  total: number
  page: number
  page_size: number
}

function getDocuments(kbId: string, params: DocumentListParams): Promise<DocumentListResponse>

// 删除文档接口
function deleteDocument(kbId: string, docId: string): Promise<{ success: boolean }>

// 召回测试接口
interface RecallTestParams {
  query: string
  top_k?: number
  score_threshold?: number
}

interface RecallResult {
  content: string
  score: number
  document_id: string
  document_title: string
}

interface RecallTestResponse {
  results: RecallResult[]
  elapsed_ms: number
}

function recallTest(kbId: string, params: RecallTestParams): Promise<RecallTestResponse>
```

### 后端API端点

```python
# app/api/knowledge_base.py

# GET /api/knowledge-bases/{kb_id}/documents
# 获取文档列表，支持分页和搜索
@router.get("/{kb_id}/documents")
def list_documents(
    kb_id: str,
    page: int = 1,
    page_size: int = 20,
    keyword: str = None,
    db: Session = Depends(get_db)
) -> DocumentListResponse

# DELETE /api/knowledge-bases/{kb_id}/documents/{doc_id}
# 删除文档
@router.delete("/{kb_id}/documents/{doc_id}")
def delete_document(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
) -> dict

# POST /api/knowledge-bases/{kb_id}/recall-test
# 召回测试
@router.post("/{kb_id}/recall-test")
async def recall_test(
    kb_id: str,
    params: RecallTestParams,
    db: Session = Depends(get_db)
) -> RecallTestResponse
```

## Data Models

### 文档列表响应模型

```python
class DocumentItem(BaseModel):
    id: str
    title: str
    word_count: int
    source_type: str
    created_at: str
    status: str

class DocumentListResponse(BaseModel):
    items: List[DocumentItem]
    total: int
    page: int
    page_size: int
```

### 召回测试模型

```python
class RecallTestParams(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)
    score_threshold: float = Field(default=0.0, ge=0, le=1)

class RecallResult(BaseModel):
    content: str
    score: float
    document_id: str
    document_title: str

class RecallTestResponse(BaseModel):
    results: List[RecallResult]
    elapsed_ms: float
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: 文档搜索过滤正确性

*For any* 文档列表和搜索关键词，搜索结果中的所有文档标题都应该包含该关键词（不区分大小写）。

**Validates: Requirements 2.2, 5.1**

### Property 2: 文档删除一致性

*For any* 已存在的文档，删除操作成功后，再次查询该文档应返回404错误。

**Validates: Requirements 2.6, 5.2**

### Property 3: 参数边界约束

*For any* Top K 参数输入值，系统应将其限制在 [1, 20] 范围内；*For any* 分数阈值参数输入值，系统应将其限制在 [0, 1] 范围内。

**Validates: Requirements 3.5, 3.6**

### Property 4: 设置保存 Round-Trip

*For any* 有效的知识库设置，保存后再次获取应返回相同的设置值。

**Validates: Requirements 4.4**

### Property 5: 召回结果格式完整性

*For any* 召回测试响应，每个结果项都应包含 content、score、document_id、document_title 字段，且 score 在 [0, 1] 范围内。

**Validates: Requirements 3.3, 5.4**

### Property 6: 文档列表统计一致性

*For any* 文档列表响应，total 字段应等于不带分页时的实际文档总数。

**Validates: Requirements 2.9, 5.5**

## Error Handling

### 前端错误处理

1. **知识库不存在**: 显示错误页面，提供返回列表链接
2. **API请求失败**: 显示错误提示，支持重试
3. **文件上传失败**: 显示具体错误原因
4. **网络超时**: 显示超时提示，支持重试

### 后端错误处理

1. **404 Not Found**: 知识库或文档不存在
2. **400 Bad Request**: 参数验证失败
3. **500 Internal Server Error**: 服务器内部错误

## Testing Strategy

### 单元测试

- 前端组件渲染测试
- API接口参数验证测试
- 错误处理测试

### 属性测试

使用 pytest + hypothesis 进行属性测试：

1. **搜索过滤属性测试**: 生成随机文档列表和关键词，验证过滤结果
2. **删除一致性属性测试**: 创建文档后删除，验证不可再访问
3. **参数边界属性测试**: 生成边界值和越界值，验证约束
4. **Round-Trip属性测试**: 生成随机设置，保存后验证一致性
5. **召回结果格式属性测试**: 验证响应格式完整性

### 集成测试

- 完整的文档管理流程测试
- 召回测试端到端测试
- 设置修改流程测试
