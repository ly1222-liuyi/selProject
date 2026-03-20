# URL爬取预览功能

## 功能说明

实现了一个**两步式**的URL爬取流程：

### 第一步：预览

1. 用户输入URL
2. 点击"预览"按钮
3. 系统爬取主页面，展示：
   - 页面标题
   - 内容预览（前500字符）
   - 内容总长度
   - 发现的链接数量
   - 预计爬取页面数
   - 部分链接列表

### 第二步：确认采集

1. 用户查看预览信息
2. 确认后点击"开始采集"
3. 系统正式爬取并存入知识库

## 后端API

### 1. 预览API

**端点**：`POST /api/query/preview-url`

**参数**：
```json
{
  "url": "https://example.com",
  "max_depth": 1
}
```

**响应**：
```json
{
  "success": true,
  "message": "预览成功",
  "main_page": {
    "url": "https://example.com",
    "title": "页面标题",
    "content_preview": "内容预览...",
    "content_length": 5000,
    "links_count": 25
  },
  "discovered_links": ["url1", "url2", ...],
  "estimated_pages": 25
}
```

### 2. 爬取API（保持不变）

**端点**：`POST /api/query/crawl-url`

## 前端实现建议

### 修改 `frontend/src/views/query/index.vue`

添加以下状态和方法：

```typescript
// 状态
const showPreview = ref(false)  // 是否显示预览
const previewData = ref(null)   // 预览数据
const isPreview ing = ref(false) // 是否正在预览

// 预览方法
const handlePreview = async () => {
  if (!inputValue.value.trim()) {
    ElMessage.warning('请输入URL')
    return
  }
  
  isPreviewing.value = true
  
  try {
    const response = await previewUrl({
      url: inputValue.value,
      max_depth: 1
    })
    
    if (response.success) {
      previewData.value = response
      showPreview.value = true
    } else {
      ElMessage.error(response.error || '预览失败')
    }
  } catch (error) {
    ElMessage.error('预览失败')
  } finally {
    isPreviewing.value = false
  }
}

// 确认采集方法
const handleConfirmCrawl = async () => {
  showPreview.value = false
  // 调用原有的handleCrawlUrl方法
  await handleCrawlUrl()
}
```

### UI布局建议

```vue
<template>
  <!-- 原有搜索框 -->
  <div class="search-box">
    <input v-model="inputValue" />
    <button @click="handlePreview">预览</button>
  </div>
  
  <!-- 预览对话框 -->
  <el-dialog v-model="showPreview" title="爬取预览" width="800px">
    <div v-if="previewData">
      <!-- 主页面信息 -->
      <div class="preview-section">
        <h3>页面信息</h3>
        <p><strong>标题：</strong>{{ previewData.main_page.title }}</p>
        <p><strong>URL：</strong>{{ previewData.main_page.url }}</p>
        <p><strong>内容长度：</strong>{{ previewData.main_page.content_length }} 字符</p>
        <p><strong>发现链接：</strong>{{ previewData.main_page.links_count }} 个</p>
        <p><strong>预计爬取：</strong>{{ previewData.estimated_pages }} 个页面</p>
      </div>
      
      <!-- 内容预览 -->
      <div class="preview-section">
        <h3>内容预览</h3>
        <div class="content-preview">
          {{ previewData.main_page.content_preview }}
        </div>
      </div>
      
      <!-- 链接列表 -->
      <div class="preview-section">
        <h3>发现的链接（部分）</h3>
        <ul class="links-list">
          <li v-for="link in previewData.discovered_links" :key="link">
            {{ link }}
          </li>
        </ul>
      </div>
    </div>
    
    <template #footer>
      <el-button @click="showPreview = false">取消</el-button>
      <el-button type="primary" @click="handleConfirmCrawl">
        开始采集
      </el-button>
    </template>
  </el-dialog>
</template>

<style scoped>
.preview-section {
  margin-bottom: 20px;
  padding: 15px;
  background: #f5f5f5;
  border-radius: 8px;
}

.preview-section h3 {
  margin-bottom: 10px;
  color: #333;
}

.content-preview {
  max-height: 200px;
  overflow-y: auto;
  padding: 10px;
  background: white;
  border-radius: 4px;
  white-space: pre-wrap;
  word-break: break-word;
}

.links-list {
  max-height: 150px;
  overflow-y: auto;
  padding-left: 20px;
}

.links-list li {
  margin-bottom: 5px;
  color: #666;
  font-size: 14px;
}
</style>
```

## 使用流程

1. **用户输入URL**
   - 在搜索框输入要爬取的URL

2. **点击预览**
   - 系统爬取主页面
   - 显示预览对话框
   - 展示页面信息、内容预览、链接列表

3. **查看预览信息**
   - 用户确认页面内容是否正确
   - 查看预计爬取的页面数
   - 查看发现的链接

4. **确认采集**
   - 点击"开始采集"按钮
   - 系统正式爬取并存入知识库
   - 显示采集进度和结果

5. **取消**
   - 如果不满意，点击"取消"
   - 可以修改URL重新预览

## 优势

1. **用户可控**：用户可以在采集前确认内容
2. **避免浪费**：避免爬取错误的URL
3. **信息透明**：清楚知道会爬取多少页面
4. **体验更好**：符合用户预期的交互流程

## 测试

重启后端后，可以测试：

```bash
# 测试预览API
curl -X POST "http://localhost:8000/api/query/preview-url?url=https://www.baidu.com&max_depth=1"
```

预期返回页面预览信息。
