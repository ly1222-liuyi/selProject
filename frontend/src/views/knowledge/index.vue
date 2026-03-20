<template>
  <div class="knowledge-page">
    <!-- API 文档视图 -->
    <div v-if="showApiView" class="api-doc-view">
      <!-- 顶部导航 -->
      <div class="api-header">
        <div class="header-left">
          <el-button text @click="closeApiView" class="back-btn">
            <span>知识库</span>
          </el-button>
          <span class="header-divider">/</span>
          <span class="header-title">API</span>
        </div>
        <div class="header-right">
          <span class="api-endpoint-label">API 服务器</span>
          <div class="api-endpoint-box">
            <span class="endpoint-url">{{ apiBaseUrl }}</span>
            <el-button text class="copy-btn" @click="copyApiEndpoint">
              <el-icon><DocumentCopy /></el-icon>
            </el-button>
          </div>
          <el-button class="run-btn" @click="openApiPlayground">
            <el-icon><VideoPlay /></el-icon>
            <span>运行中</span>
          </el-button>
          <el-button type="primary" @click="openApiDocs">
            <el-icon><Document /></el-icon>
            <span>API 文档</span>
          </el-button>
        </div>
      </div>

      <!-- 主内容区域 -->
      <div class="api-main-content">
        <!-- 左侧文档内容 -->
        <div class="api-doc-content">
          <h1 class="doc-title">知识库 API</h1>
          
          <!-- 鉴权部分 -->
          <section class="doc-section" id="auth">
            <h2 class="section-title">鉴权</h2>
            <p class="section-desc">
              Dify Service API 使用 <code class="inline-code">API-Key</code> 进行鉴权。
            </p>
            <p class="section-desc">
              建议开发者把 <code class="inline-code">API-Key</code> 放在后端存储，而不是前端或者客户端暴露给用户，以免 <code class="inline-code">API-Key</code> 泄露，导致财产损失。
            </p>
            <p class="section-desc">
              所有 API 请求都应在 <strong>Authorization</strong> HTTP Header 中包含您的 <code class="inline-code">API-Key</code>，如下所示：
            </p>
            <div class="code-block">
              <div class="code-header">Code</div>
              <pre class="code-content"><code>Authorization: Bearer {API_KEY}</code></pre>
            </div>
          </section>

          <!-- 通过文本创建文档 -->
          <section class="doc-section" id="create-by-text">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/document/create-by-text</code>
            </div>
            <h2 class="section-title">通过文本创建文档</h2>
            <p class="section-desc">
              此接口基于已存在知识库，在此知识库的基础上通过文本创建新的文档
            </p>
            
            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档名称</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>text</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档内容</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>indexing_technique</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">索引方式：high_quality 高质量 / economy 经济</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>process_rule</code></span>
                <span class="param-type">object</span>
                <span class="param-desc">处理规则</span>
              </div>
            </div>

            <div class="request-example">
              <div class="example-header">Request</div>
              <pre class="code-content"><code>POST  /datasets/{dataset_id}/document/create-by-text</code></pre>
            </div>
          </section>

          <!-- 通过文件创建文档 -->
          <section class="doc-section" id="create-by-file">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/document/create-by-file</code>
            </div>
            <h2 class="section-title">通过文件创建文档</h2>
            <p class="section-desc">
              此接口基于已存在知识库，在此知识库的基础上通过文件创建新的文档
            </p>
            
            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body (multipart/form-data)</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>file</code></span>
                <span class="param-type">file</span>
                <span class="param-desc">要上传的文件</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>data</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">JSON 格式的处理规则配置</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/document/create-by-file' \
  -H 'Authorization: Bearer {api_key}' \
  -F 'file=@/path/to/file.txt' \
  -F 'data={"indexing_technique":"high_quality","process_rule":{"mode":"automatic"}}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "document": {
    "id": "",
    "position": 1,
    "data_source_type": "upload_file",
    "data_source_info": { "upload_file_id": "" },
    "dataset_process_rule_id": "",
    "name": "Dify.txt",
    "created_from": "api",
    "created_by": "",
    "created_at": 1695308667,
    "tokens": 0,
    "indexing_status": "waiting",
    "error": null,
    "enabled": true,
    "disabled_at": null,
    "disabled_by": null,
    "archived": false,
    "display_status": "queuing",
    "word_count": 0,
    "hit_count": 0,
    "doc_form": "text_model"
  },
  "batch": ""
}</code></pre>
            </div>
          </section>

          <!-- 创建空知识库 -->
          <section class="doc-section" id="create-empty">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets</code>
            </div>
            <h2 class="section-title">创建空知识库</h2>
            <p class="section-desc">
              创建一个空的知识库
            </p>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库名称（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>description</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库描述（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>permission</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">权限：only_me / all_team_members</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"name": "知识库名称"}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "id": "",
  "name": "name",
  "description": null,
  "provider": "vendor",
  "permission": "only_me",
  "data_source_type": null,
  "indexing_technique": null,
  "app_count": 0,
  "document_count": 0,
  "word_count": 0,
  "created_by": "",
  "created_at": 1695636173,
  "updated_by": "",
  "updated_at": 1695636173,
  "embedding_model": null,
  "embedding_model_provider": null,
  "embedding_available": null
}</code></pre>
            </div>
          </section>

          <!-- 知识库列表 -->
          <section class="doc-section" id="list-datasets">
            <div class="api-method">
              <span class="method-badge get">GET</span>
              <code class="api-path">/datasets</code>
            </div>
            <h2 class="section-title">知识库列表</h2>
            <p class="section-desc">
              获取知识库列表
            </p>

            <h3 class="subsection-title">Query Parameters</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>page</code></span>
                <span class="param-type">integer</span>
                <span class="param-desc">页码，默认 1</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>limit</code></span>
                <span class="param-type">integer</span>
                <span class="param-desc">每页数量，默认 20，最大 100</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X GET '{{ apiBaseUrl }}/datasets?page=1&amp;limit=20' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "data": [
    {
      "id": "",
      "name": "name",
      "description": "desc",
      "permission": "only_me",
      "data_source_type": "upload_file",
      "indexing_technique": "",
      "app_count": 2,
      "document_count": 10,
      "word_count": 1200,
      "created_by": "",
      "created_at": "",
      "updated_by": "",
      "updated_at": ""
    }
  ],
  "has_more": true,
  "limit": 20,
  "total": 50,
  "page": 1
}</code></pre>
            </div>
          </section>

          <!-- 删除知识库 -->
          <section class="doc-section" id="delete-dataset">
            <div class="api-method">
              <span class="method-badge delete">DELETE</span>
              <code class="api-path">/datasets/{dataset_id}</code>
            </div>
            <h2 class="section-title">删除知识库</h2>
            <p class="section-desc">
              删除指定的知识库
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X DELETE '{{ apiBaseUrl }}/datasets/{dataset_id}' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>204 No Content</code></pre>
            </div>
          </section>

          <!-- 通过文本更新文档 -->
          <section class="doc-section" id="update-by-text">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/update-by-text</code>
            </div>
            <h2 class="section-title">通过文本更新文档</h2>
            <p class="section-desc">
              此接口基于已存在知识库，通过文本更新文档
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档名称（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>text</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档内容（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>process_rule</code></span>
                <span class="param-type">object</span>
                <span class="param-desc">处理规则（选填）</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/update-by-text' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"name": "name.txt", "text": "更新后的文档内容"}'</code></pre>
            </div>
          </section>

          <!-- 通过文件更新文档 -->
          <section class="doc-section" id="update-by-file">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/update-by-file</code>
            </div>
            <h2 class="section-title">通过文件更新文档</h2>
            <p class="section-desc">
              此接口基于已存在知识库，通过文件更新文档
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/update-by-file' \
  -H 'Authorization: Bearer {api_key}' \
  -F 'file=@/path/to/file.txt' \
  -F 'data={"process_rule":{"mode":"automatic"}}'</code></pre>
            </div>
          </section>

          <!-- 获取文档嵌入状态 -->
          <section class="doc-section" id="indexing-status">
            <div class="api-method">
              <span class="method-badge get">GET</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{batch}/indexing-status</code>
            </div>
            <h2 class="section-title">获取文档嵌入状态（进度）</h2>
            <p class="section-desc">
              获取文档的嵌入处理状态和进度
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>batch</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">批次号（创建文档时返回）</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X GET '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{batch}/indexing-status' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "data": [{
    "id": "",
    "indexing_status": "indexing",
    "processing_started_at": 1681623462.0,
    "parsing_completed_at": 1681623462.0,
    "cleaning_completed_at": 1681623462.0,
    "splitting_completed_at": 1681623462.0,
    "completed_at": null,
    "paused_at": null,
    "error": null,
    "stopped_at": null,
    "completed_segments": 24,
    "total_segments": 100
  }]
}</code></pre>
            </div>
          </section>

          <!-- 删除文档 -->
          <section class="doc-section" id="delete-document">
            <div class="api-method">
              <span class="method-badge delete">DELETE</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}</code>
            </div>
            <h2 class="section-title">删除文档</h2>
            <p class="section-desc">
              删除指定的文档
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X DELETE '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>204 No Content</code></pre>
            </div>
          </section>

          <!-- 知识库文档列表 -->
          <section class="doc-section" id="document-list">
            <div class="api-method">
              <span class="method-badge get">GET</span>
              <code class="api-path">/datasets/{dataset_id}/documents</code>
            </div>
            <h2 class="section-title">知识库文档列表</h2>
            <p class="section-desc">
              获取知识库中的文档列表
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Query Parameters</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>keyword</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">搜索关键词（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>page</code></span>
                <span class="param-type">integer</span>
                <span class="param-desc">页码，默认 1</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>limit</code></span>
                <span class="param-type">integer</span>
                <span class="param-desc">每页数量，默认 20</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X GET '{{ apiBaseUrl }}/datasets/{dataset_id}/documents?page=1&amp;limit=20' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "data": [
    {
      "id": "",
      "position": 1,
      "data_source_type": "file_upload",
      "data_source_info": null,
      "dataset_process_rule_id": null,
      "name": "dify",
      "created_from": "",
      "created_by": "",
      "created_at": 1681623639,
      "tokens": 0,
      "indexing_status": "waiting",
      "error": null,
      "enabled": true,
      "disabled_at": null,
      "disabled_by": null,
      "archived": false
    }
  ],
  "has_more": false,
  "limit": 20,
  "total": 9,
  "page": 1
}</code></pre>
            </div>
          </section>

          <!-- 新增分段 -->
          <section class="doc-section" id="add-segment">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/segments</code>
            </div>
            <h2 class="section-title">新增分段</h2>
            <p class="section-desc">
              为文档新增分段（Chunk）
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segments</code></span>
                <span class="param-type">array</span>
                <span class="param-desc">分段数组</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segments[].content</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">分段内容（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segments[].answer</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">Q&A 模式的答案（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segments[].keywords</code></span>
                <span class="param-type">array</span>
                <span class="param-desc">关键词数组（选填）</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/segments' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"segments": [{"content": "分段内容", "answer": "答案", "keywords": ["关键词1"]}]}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "data": [{
    "id": "",
    "position": 1,
    "document_id": "",
    "content": "分段内容",
    "answer": "答案",
    "word_count": 25,
    "tokens": 0,
    "keywords": ["关键词1"],
    "index_node_id": "",
    "index_node_hash": "",
    "hit_count": 0,
    "enabled": true,
    "status": "completed",
    "created_by": "",
    "created_at": 1695312007,
    "indexing_at": 1695312007,
    "completed_at": 1695312007,
    "error": null
  }],
  "doc_form": "text_model"
}</code></pre>
            </div>
          </section>

          <!-- 查询文档分段 -->
          <section class="doc-section" id="query-segments">
            <div class="api-method">
              <span class="method-badge get">GET</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/segments</code>
            </div>
            <h2 class="section-title">查询文档分段</h2>
            <p class="section-desc">
              查询文档的分段列表
            </p>

            <h3 class="subsection-title">Query Parameters</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>keyword</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">搜索关键词（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>status</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">状态：completed / indexing / error</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X GET '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/segments' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>
          </section>

          <!-- 删除文档分段 -->
          <section class="doc-section" id="delete-segment">
            <div class="api-method">
              <span class="method-badge delete">DELETE</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}</code>
            </div>
            <h2 class="section-title">删除文档分段</h2>
            <p class="section-desc">
              删除指定的文档分段
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segment_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">分段 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X DELETE '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>204 No Content</code></pre>
            </div>
          </section>

          <!-- 更新文档分段 -->
          <section class="doc-section" id="update-segment">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}</code>
            </div>
            <h2 class="section-title">更新文档分段</h2>
            <p class="section-desc">
              更新指定的文档分段
            </p>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segment.content</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">分段内容（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segment.answer</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">Q&A 模式的答案（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segment.keywords</code></span>
                <span class="param-type">array</span>
                <span class="param-desc">关键词数组（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>segment.enabled</code></span>
                <span class="param-type">boolean</span>
                <span class="param-desc">是否启用</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"segment": {"content": "更新后的内容", "enabled": true}}'</code></pre>
            </div>
          </section>

          <!-- 获取上传文件 -->
          <section class="doc-section" id="upload-file">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/files/upload</code>
            </div>
            <h2 class="section-title">获取上传文件</h2>
            <p class="section-desc">
              上传文件到知识库，支持 txt, markdown, md, pdf, html, xlsx, docx, csv 等格式
            </p>

            <h3 class="subsection-title">Request Body (multipart/form-data)</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>file</code></span>
                <span class="param-type">file</span>
                <span class="param-desc">要上传的文件（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>user</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">用户标识（必填）</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/files/upload' \
  -H 'Authorization: Bearer {api_key}' \
  -F 'file=@/path/to/file.txt' \
  -F 'user=abc-123'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "id": "file-id",
  "name": "file.txt",
  "size": 1024,
  "extension": "txt",
  "mime_type": "text/plain",
  "created_by": "abc-123",
  "created_at": 1695308667
}</code></pre>
            </div>
          </section>

          <!-- 检索知识库 -->
          <section class="doc-section" id="retrieve">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/retrieve</code>
            </div>
            <h2 class="section-title">检索知识库</h2>
            <p class="section-desc">
              在知识库中检索相关内容，返回最相关的分段
            </p>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>query</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">检索查询内容（必填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>retrieval_model</code></span>
                <span class="param-type">object</span>
                <span class="param-desc">检索模型配置（选填）</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>retrieval_model.search_method</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">检索方式：keyword_search / semantic_search / full_text_search / hybrid_search</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>retrieval_model.top_k</code></span>
                <span class="param-type">integer</span>
                <span class="param-desc">返回结果数量，默认 3</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>retrieval_model.score_threshold</code></span>
                <span class="param-type">number</span>
                <span class="param-desc">相似度阈值，0-1 之间</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/retrieve' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "检索内容",
    "retrieval_model": {
      "search_method": "semantic_search",
      "top_k": 3,
      "score_threshold_enabled": true,
      "score_threshold": 0.5
    }
  }'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "query": { "content": "检索内容" },
  "records": [
    {
      "segment": {
        "id": "segment-id",
        "position": 1,
        "document_id": "doc-id",
        "content": "匹配的内容",
        "word_count": 847,
        "tokens": 280,
        "keywords": ["关键词"],
        "hit_count": 0,
        "enabled": true,
        "status": "completed",
        "document": {
          "id": "doc-id",
          "data_source_type": "upload_file",
          "name": "readme.txt"
        }
      },
      "score": 0.85
    }
  ]
}</code></pre>
            </div>
          </section>

          <!-- 新增元数据 -->
          <section class="doc-section" id="add-metadata">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/metadata</code>
            </div>
            <h2 class="section-title">新增元数据</h2>
            <p class="section-desc">
              为知识库新增自定义元数据字段
            </p>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>type</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据类型：string / number / time</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据名称</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/metadata' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"type": "string", "name": "author"}'</code></pre>
            </div>
          </section>

          <!-- 更新元数据 -->
          <section class="doc-section" id="update-metadata">
            <div class="api-method">
              <span class="method-badge put">PUT</span>
              <code class="api-path">/datasets/{dataset_id}/metadata/{metadata_id}</code>
            </div>
            <h2 class="section-title">更新元数据</h2>
            <p class="section-desc">
              更新知识库的自定义元数据字段
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据名称（必填）</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X PUT '{{ apiBaseUrl }}/datasets/{dataset_id}/metadata/{metadata_id}' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"name": "new_author"}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "id": "metadata-id",
  "type": "string",
  "name": "new_author"
}</code></pre>
            </div>
          </section>

          <!-- 删除元数据 -->
          <section class="doc-section" id="delete-metadata">
            <div class="api-method">
              <span class="method-badge delete">DELETE</span>
              <code class="api-path">/datasets/{dataset_id}/metadata/{metadata_id}</code>
            </div>
            <h2 class="section-title">删除元数据</h2>
            <p class="section-desc">
              删除知识库的自定义元数据字段
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X DELETE '{{ apiBaseUrl }}/datasets/{dataset_id}/metadata/{metadata_id}' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>204 No Content</code></pre>
            </div>
          </section>

          <!-- 启用/禁用内置元数据 -->
          <section class="doc-section" id="toggle-metadata">
            <div class="api-method">
              <span class="method-badge post">POST</span>
              <code class="api-path">/datasets/{dataset_id}/metadata/built-in/{action}</code>
            </div>
            <h2 class="section-title">启用/禁用内置元数据</h2>
            <p class="section-desc">
              启用或禁用知识库的内置元数据字段
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>action</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">操作类型：enable（启用）/ disable（禁用）</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_name</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">内置元数据名称，如 document_name、segment_index、paragraph_index</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X POST '{{ apiBaseUrl }}/datasets/{dataset_id}/metadata/built-in/enable' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{"metadata_name": "document_name"}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "result": "success"
}</code></pre>
            </div>
          </section>

          <!-- 更新文档元数据 -->
          <section class="doc-section" id="update-doc-metadata">
            <div class="api-method">
              <span class="method-badge put">PUT</span>
              <code class="api-path">/datasets/{dataset_id}/documents/{document_id}/metadata</code>
            </div>
            <h2 class="section-title">更新文档元数据</h2>
            <p class="section-desc">
              更新指定文档的元数据值
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>document_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">文档 ID</span>
              </div>
            </div>

            <h3 class="subsection-title">Request Body</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_list</code></span>
                <span class="param-type">array</span>
                <span class="param-desc">元数据列表</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_list[].id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">元数据 ID</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>metadata_list[].value</code></span>
                <span class="param-type">string/number</span>
                <span class="param-desc">元数据值</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X PUT '{{ apiBaseUrl }}/datasets/{dataset_id}/documents/{document_id}/metadata' \
  -H 'Authorization: Bearer {api_key}' \
  -H 'Content-Type: application/json' \
  -d '{
    "metadata_list": [
      {"id": "metadata-id-1", "value": "张三"},
      {"id": "metadata-id-2", "value": 2024}
    ]
  }'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "result": "success",
  "document_id": "document-id",
  "metadata": [
    {"id": "metadata-id-1", "name": "author", "type": "string", "value": "张三"},
    {"id": "metadata-id-2", "name": "year", "type": "number", "value": 2024}
  ]
}</code></pre>
            </div>
          </section>

          <!-- 查询知识库元数据列表 -->
          <section class="doc-section" id="list-metadata">
            <div class="api-method">
              <span class="method-badge get">GET</span>
              <code class="api-path">/datasets/{dataset_id}/metadata</code>
            </div>
            <h2 class="section-title">查询知识库元数据列表</h2>
            <p class="section-desc">
              获取知识库的所有元数据字段列表，包括内置元数据和自定义元数据
            </p>

            <h3 class="subsection-title">Path</h3>
            <div class="param-table">
              <div class="param-row header">
                <span class="param-name">名称</span>
                <span class="param-type">类型</span>
                <span class="param-desc">描述</span>
              </div>
              <div class="param-row">
                <span class="param-name"><code>dataset_id</code></span>
                <span class="param-type">string</span>
                <span class="param-desc">知识库 ID</span>
              </div>
            </div>

            <div class="code-block">
              <div class="code-header">Request</div>
              <pre class="code-content"><code>curl -X GET '{{ apiBaseUrl }}/datasets/{dataset_id}/metadata' \
  -H 'Authorization: Bearer {api_key}'</code></pre>
            </div>

            <div class="code-block">
              <div class="code-header">Response</div>
              <pre class="code-content"><code>{
  "doc_metadata": [
    {
      "id": "built-in-1",
      "type": "string",
      "name": "document_name",
      "built_in": true,
      "enabled": true
    },
    {
      "id": "built-in-2",
      "type": "number",
      "name": "segment_index",
      "built_in": true,
      "enabled": true
    },
    {
      "id": "custom-1",
      "type": "string",
      "name": "author",
      "built_in": false,
      "enabled": true
    },
    {
      "id": "custom-2",
      "type": "number",
      "name": "year",
      "built_in": false,
      "enabled": true
    }
  ]
}</code></pre>
            </div>
          </section>

        </div>

        <!-- 右侧目录导航 -->
        <div class="api-toc">
          <div class="toc-header">
            <span class="toc-title">目录</span>
            <el-button text class="toc-close" @click="showApiView = false">
              <el-icon><Close /></el-icon>
            </el-button>
          </div>
          <div class="toc-list">
            <a href="#auth" class="toc-item" :class="{ active: activeTocItem === 'auth' }" @click.prevent="scrollToSection('auth')">鉴权</a>
            <a href="#create-by-text" class="toc-item" :class="{ active: activeTocItem === 'create-by-text' }" @click.prevent="scrollToSection('create-by-text')">通过文本创建文档</a>
            <a href="#create-by-file" class="toc-item" :class="{ active: activeTocItem === 'create-by-file' }" @click.prevent="scrollToSection('create-by-file')">通过文件创建文档</a>
            <a href="#create-empty" class="toc-item" :class="{ active: activeTocItem === 'create-empty' }" @click.prevent="scrollToSection('create-empty')">创建空知识库</a>
            <a href="#list-datasets" class="toc-item" :class="{ active: activeTocItem === 'list-datasets' }" @click.prevent="scrollToSection('list-datasets')">知识库列表</a>
            <a href="#delete-dataset" class="toc-item" :class="{ active: activeTocItem === 'delete-dataset' }" @click.prevent="scrollToSection('delete-dataset')">删除知识库</a>
            <a href="#update-by-text" class="toc-item" :class="{ active: activeTocItem === 'update-by-text' }" @click.prevent="scrollToSection('update-by-text')">通过文本更新文档</a>
            <a href="#update-by-file" class="toc-item" :class="{ active: activeTocItem === 'update-by-file' }" @click.prevent="scrollToSection('update-by-file')">通过文件更新文档</a>
            <a href="#indexing-status" class="toc-item" :class="{ active: activeTocItem === 'indexing-status' }" @click.prevent="scrollToSection('indexing-status')">获取文档嵌入状态（进度）</a>
            <a href="#delete-document" class="toc-item" :class="{ active: activeTocItem === 'delete-document' }" @click.prevent="scrollToSection('delete-document')">删除文档</a>
            <a href="#document-list" class="toc-item" :class="{ active: activeTocItem === 'document-list' }" @click.prevent="scrollToSection('document-list')">知识库文档列表</a>
            <a href="#add-segment" class="toc-item" :class="{ active: activeTocItem === 'add-segment' }" @click.prevent="scrollToSection('add-segment')">新增分段</a>
            <a href="#query-segments" class="toc-item" :class="{ active: activeTocItem === 'query-segments' }" @click.prevent="scrollToSection('query-segments')">查询文档分段</a>
            <a href="#delete-segment" class="toc-item" :class="{ active: activeTocItem === 'delete-segment' }" @click.prevent="scrollToSection('delete-segment')">删除文档分段</a>
            <a href="#update-segment" class="toc-item" :class="{ active: activeTocItem === 'update-segment' }" @click.prevent="scrollToSection('update-segment')">更新文档分段</a>
            <a href="#upload-file" class="toc-item" :class="{ active: activeTocItem === 'upload-file' }" @click.prevent="scrollToSection('upload-file')">获取上传文件</a>
            <a href="#retrieve" class="toc-item" :class="{ active: activeTocItem === 'retrieve' }" @click.prevent="scrollToSection('retrieve')">检索知识库</a>
            <a href="#add-metadata" class="toc-item" :class="{ active: activeTocItem === 'add-metadata' }" @click.prevent="scrollToSection('add-metadata')">新增元数据</a>
            <a href="#update-metadata" class="toc-item" :class="{ active: activeTocItem === 'update-metadata' }" @click.prevent="scrollToSection('update-metadata')">更新元数据</a>
            <a href="#delete-metadata" class="toc-item" :class="{ active: activeTocItem === 'delete-metadata' }" @click.prevent="scrollToSection('delete-metadata')">删除元数据</a>
            <a href="#toggle-metadata" class="toc-item" :class="{ active: activeTocItem === 'toggle-metadata' }" @click.prevent="scrollToSection('toggle-metadata')">启用/禁用内置元数据</a>
            <a href="#update-doc-metadata" class="toc-item" :class="{ active: activeTocItem === 'update-doc-metadata' }" @click.prevent="scrollToSection('update-doc-metadata')">更新文档元数据</a>
            <a href="#list-metadata" class="toc-item" :class="{ active: activeTocItem === 'list-metadata' }" @click.prevent="scrollToSection('list-metadata')">查询知识库元数据列表</a>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建知识库向导视图 -->
    <div v-else-if="showCreateWizard" class="create-wizard-view">
      <!-- 顶部导航 -->
      <div class="wizard-header">
        <el-button text @click="cancelCreate" class="back-btn">
          <el-icon><ArrowLeft /></el-icon>
          <span>知识库</span>
        </el-button>
        
        <!-- 步骤指示器 -->
        <div class="wizard-steps">
          <div 
            v-for="(step, index) in wizardSteps" 
            :key="index"
            class="step-item"
            :class="{ 
              active: currentStep === index,
              completed: currentStep > index
            }"
          >
            <div class="step-number">
              <span v-if="currentStep > index">✓</span>
              <span v-else>{{ index + 1 }}</span>
            </div>
            <span class="step-label">{{ step.label }}</span>
          </div>
        </div>
        
        <div class="wizard-actions">
          <el-button @click="cancelCreate">取消</el-button>
        </div>
      </div>

      <!-- 步骤内容 -->
      <div class="wizard-content">
        <!-- 步骤1: 选择数据源 -->
        <div v-if="currentStep === 0" class="step-content">
          <h2 class="step-title">选择数据源</h2>
          
          <div class="source-options">
            <div 
              class="source-option"
              :class="{ active: createForm.sourceType === 'file' }"
              @click="createForm.sourceType = 'file'"
            >
              <div class="option-icon file-icon">
                <el-icon><Document /></el-icon>
              </div>
              <span class="option-label">导入已有文件</span>
            </div>
            
            <div 
              class="source-option"
              :class="{ active: createForm.sourceType === 'notion' }"
              @click="createForm.sourceType = 'notion'"
            >
              <div class="option-icon notion-icon">
                <el-icon><Notebook /></el-icon>
              </div>
              <span class="option-label">同步自 Notion 内容</span>
            </div>
            
            <div 
              class="source-option"
              :class="{ active: createForm.sourceType === 'web' }"
              @click="createForm.sourceType = 'web'"
            >
              <div class="option-icon web-icon">
                <el-icon><Link /></el-icon>
              </div>
              <span class="option-label">同步自 Web 站点</span>
            </div>
          </div>

          <!-- 文件上传区域 -->
          <div v-if="createForm.sourceType === 'file'" class="upload-section">
            <h3 class="section-title">上传文本文件</h3>
            <div class="upload-area" @click="triggerFileUpload" @drop.prevent="handleFileDrop" @dragover.prevent>
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <div class="upload-text">
                <span>拖放文件至此，或者</span>
                <el-link type="primary">选择文件</el-link>
              </div>
              <div class="upload-hint">
                支持 TXT、MARKDOWN、MDX、PDF、HTML、XLSX、XLS、DOCX、CSV、MD、HTM 等文件格式，单个文件不超过 15MB
              </div>
              <input 
                ref="fileInputRef"
                type="file" 
                multiple 
                accept=".txt,.md,.mdx,.pdf,.html,.htm,.xlsx,.xls,.docx,.csv,.markdown"
                style="display: none"
                @change="handleFileSelect"
              />
            </div>
            
            <!-- 已上传文件列表 -->
            <div v-if="uploadedFiles.length > 0" class="uploaded-files">
              <div 
                v-for="(file, index) in uploadedFiles" 
                :key="index"
                class="file-item"
              >
                <el-icon class="file-icon"><Document /></el-icon>
                <span class="file-name">{{ file.name }}</span>
                <span class="file-size">{{ formatFileSize(file.size) }}</span>
                <el-button text type="danger" @click="removeFile(index)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </div>
            
            <!-- 下一步按钮 - 始终显示在上传区域右下角 -->
            <div class="next-step-row">
              <el-button type="primary" class="next-step-btn" @click="nextStep" :disabled="!canProceed">
                下一步
                <el-icon class="arrow-icon"><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>

          <!-- Web站点输入 -->
          <div v-if="createForm.sourceType === 'web'" class="web-section">
            <h3 class="section-title">输入网站URL</h3>
            <el-input 
              v-model="createForm.webUrl" 
              placeholder="请输入要同步的网站URL，如 https://example.com"
              size="large"
            >
              <template #prefix>
                <el-icon><Link /></el-icon>
              </template>
            </el-input>
            <div class="web-hint">
              系统将自动爬取该网站的内容并导入知识库
            </div>
          </div>

          <!-- Notion 连接 -->
          <div v-if="createForm.sourceType === 'notion'" class="notion-section">
            <h3 class="section-title">连接 Notion</h3>
            <el-button type="primary" size="large">
              <el-icon><Connection /></el-icon>
              连接 Notion 账户
            </el-button>
            <div class="notion-hint">
              连接后可以选择要同步的 Notion 页面
            </div>
          </div>

          <div class="step-footer">
            <el-link type="primary" @click="skipToEmpty">
              <el-icon><Plus /></el-icon>
              创建一个空知识库
            </el-link>
          </div>
        </div>

        <!-- 步骤2: 文本分段与清洗 -->
        <div v-if="currentStep === 1" class="step-content step-content-wide">
          <div class="segment-page-layout">
            <!-- 左侧：设置区域 -->
            <div class="segment-settings-panel">
              <!-- 分段设置 - 可折叠下拉框 -->
              <div class="settings-block collapsible-block segment-settings-block">
                <div class="block-title-row clickable" @click="toggleSection('segmentSettings')">
                  <span class="block-title">分段设置</span>
                  <el-icon class="collapse-icon" :class="{ expanded: expandedSections.segmentSettings }">
                    <ArrowDown />
                  </el-icon>
                </div>
                
                <el-collapse-transition>
                  <div v-show="expandedSections.segmentSettings" class="segment-settings-content">
                    <!-- 通用模式 - 整体蓝色边框 -->
                    <div 
                      class="mode-container general-mode" 
                      :class="{ active: createForm.segmentMode === 'general' }"
                      @click="createForm.segmentMode = 'general'"
                    >
                      <!-- 标题行 -->
                      <div class="mode-header">
                        <div class="mode-icon blue">
                          <el-icon><Setting /></el-icon>
                        </div>
                        <div class="mode-info">
                          <span class="mode-name">通用</span>
                          <span class="mode-desc-text">通用文本分块模式，检索和召回的块是相同的</span>
                        </div>
                      </div>

                      <!-- 通用模式设置内容 - 选中时显示 -->
                      <div v-if="createForm.segmentMode === 'general'" class="mode-content" @click.stop>
                        <!-- 三列输入 -->
                        <div class="segment-inputs-row">
                          <div class="segment-input-item">
                            <label class="input-label">
                              分段标识符 
                              <el-tooltip content="用于分割文本的标识符，如换行符 \n\n" placement="top">
                                <el-icon class="help-icon"><QuestionFilled /></el-icon>
                              </el-tooltip>
                            </label>
                            <el-input v-model="createForm.segmentIdentifier" placeholder="\n\n" />
                          </div>
                          <div class="segment-input-item">
                            <label class="input-label">分段最大长度</label>
                            <div class="input-with-suffix">
                              <el-input-number v-model="createForm.maxSegmentLength" :min="100" :max="4000" :controls="true" controls-position="right" />
                              <span class="input-suffix">tokens</span>
                            </div>
                          </div>
                          <div class="segment-input-item">
                            <label class="input-label">
                              分段重叠长度 
                              <el-tooltip placement="top">
                                <template #content>
                                  <div style="max-width: 250px;">设置分段之间的重叠长度可以保留分段之间的语义关系，提升召回效果。建议设置为最大分段长度的10%-25%</div>
                                </template>
                                <el-icon class="help-icon"><QuestionFilled /></el-icon>
                              </el-tooltip>
                            </label>
                            <div class="input-with-suffix">
                              <el-input-number v-model="createForm.overlapLength" :min="0" :max="500" :controls="true" controls-position="right" />
                              <span class="input-suffix">tokens</span>
                            </div>
                          </div>
                        </div>

                        <!-- 文本预处理规则 -->
                        <div class="preprocess-section">
                          <div class="preprocess-title">文本预处理规则</div>
                          <div class="preprocess-checkboxes">
                            <el-checkbox v-model="createForm.removeExtraSpaces">
                              替换掉连续的空格、换行符和制表符
                            </el-checkbox>
                            <el-checkbox v-model="createForm.removeUrls">
                              删除所有 URL 和电子邮件地址
                            </el-checkbox>
                          </div>
                        </div>

                        <!-- Q&A 分段选项 -->
                        <div class="qa-segment-option">
                          <el-checkbox v-model="createForm.useQASegment">
                            使用 Q&A 分段，语言
                          </el-checkbox>
                          <el-select v-model="createForm.qaLanguage" size="small" style="width: 100px; margin-left: 8px;" :disabled="!createForm.useQASegment">
                            <el-option label="Chinese" value="Chinese" />
                            <el-option label="English" value="English" />
                          </el-select>
                          <el-tooltip content="开启后将会消耗额外的 token" placement="top">
                            <el-icon class="help-icon"><QuestionFilled /></el-icon>
                          </el-tooltip>
                        </div>

                        <!-- 底部按钮 -->
                        <div class="segment-actions">
                          <el-button @click="refreshPreview" :loading="previewLoading">
                            <el-icon><Search /></el-icon>
                            预览块
                          </el-button>
                          <el-button text @click="resetSegmentSettings">重置</el-button>
                        </div>
                      </div>
                    </div>

                    <!-- 父子分段模式 - 折叠状态只显示标题 -->
                    <div 
                      class="mode-container parent-child-mode" 
                      :class="{ active: createForm.segmentMode === 'parent-child' }"
                      @click="createForm.segmentMode = 'parent-child'"
                    >
                      <div class="mode-header">
                        <div class="mode-icon orange">
                          <el-icon><Connection /></el-icon>
                        </div>
                        <div class="mode-info">
                          <span class="mode-name">父子分段</span>
                          <span class="mode-desc-text">使用父子模式时，子块用于检索，父块用作上下文</span>
                        </div>
                      </div>

                      <!-- 父子分段模式设置 - 展开时显示 -->
                      <div v-if="createForm.segmentMode === 'parent-child'" class="mode-content" @click.stop>
                        <!-- 父块设置 -->
                        <div class="parent-child-section">
                          <div class="section-header">
                            <span class="section-title">父块用作上下文</span>
                          </div>
                          <div class="parent-type-options">
                            <div 
                              class="type-option" 
                              :class="{ active: createForm.parentChunkType === 'paragraph' }"
                              @click="createForm.parentChunkType = 'paragraph'"
                            >
                              <el-radio v-model="createForm.parentChunkType" label="paragraph">段落</el-radio>
                            </div>
                            <div 
                              class="type-option" 
                              :class="{ active: createForm.parentChunkType === 'fulltext' }"
                              @click="createForm.parentChunkType = 'fulltext'"
                            >
                              <el-radio v-model="createForm.parentChunkType" label="fulltext">全文</el-radio>
                            </div>
                          </div>
                          
                          <!-- 段落模式设置 -->
                          <div v-if="createForm.parentChunkType === 'paragraph'" class="segment-inputs-row two-cols">
                            <div class="segment-input-item">
                              <label class="input-label">
                                分段标识符 
                                <el-tooltip content="用于分割父块的标识符" placement="top">
                                  <el-icon class="help-icon"><QuestionFilled /></el-icon>
                                </el-tooltip>
                              </label>
                              <el-input v-model="createForm.parentSegmentIdentifier" placeholder="\n\n" />
                            </div>
                            <div class="segment-input-item">
                              <label class="input-label">分段最大长度</label>
                              <div class="input-with-suffix">
                                <el-input-number v-model="createForm.parentMaxLength" :min="100" :max="10000" :controls="true" controls-position="right" />
                                <span class="input-suffix">tokens</span>
                              </div>
                            </div>
                          </div>
                          
                          <!-- 全文模式警告 -->
                          <div v-if="createForm.parentChunkType === 'fulltext'" class="fulltext-warning">
                            <el-icon class="warning-icon"><Warning /></el-icon>
                            <span>全文模式将整个文档作为父块，建议文档长度不超过 10000 tokens</span>
                          </div>
                        </div>

                        <!-- 子块设置 -->
                        <div class="parent-child-section">
                          <div class="section-header">
                            <span class="section-title">子块用于检索</span>
                          </div>
                          <div class="segment-inputs-row two-cols">
                            <div class="segment-input-item">
                              <label class="input-label">
                                分段标识符 
                                <el-tooltip content="用于分割子块的标识符" placement="top">
                                  <el-icon class="help-icon"><QuestionFilled /></el-icon>
                                </el-tooltip>
                              </label>
                              <el-input v-model="createForm.childSegmentIdentifier" placeholder="\n" />
                            </div>
                            <div class="segment-input-item">
                              <label class="input-label">分段最大长度</label>
                              <div class="input-with-suffix">
                                <el-input-number v-model="createForm.childMaxLength" :min="50" :max="2000" :controls="true" controls-position="right" />
                                <span class="input-suffix">tokens</span>
                              </div>
                            </div>
                          </div>
                        </div>

                        <!-- 文本预处理规则 -->
                        <div class="preprocess-section">
                          <div class="preprocess-title">文本预处理规则</div>
                          <div class="preprocess-checkboxes">
                            <el-checkbox v-model="createForm.removeExtraSpaces">
                              替换掉连续的空格、换行符和制表符
                            </el-checkbox>
                            <el-checkbox v-model="createForm.removeUrls">
                              删除所有 URL 和电子邮件地址
                            </el-checkbox>
                          </div>
                        </div>

                        <!-- Q&A 分段选项 -->
                        <div class="qa-segment-option">
                          <el-checkbox v-model="createForm.useQASegment">
                            使用 Q&A 分段，语言
                          </el-checkbox>
                          <el-select v-model="createForm.qaLanguage" size="small" style="width: 100px; margin-left: 8px;" :disabled="!createForm.useQASegment">
                            <el-option label="Chinese" value="Chinese" />
                            <el-option label="English" value="English" />
                          </el-select>
                          <el-tooltip content="开启后将会消耗额外的 token" placement="top">
                            <el-icon class="help-icon"><QuestionFilled /></el-icon>
                          </el-tooltip>
                        </div>

                        <!-- 底部按钮 -->
                        <div class="segment-actions">
                          <el-button @click="refreshPreview" :loading="previewLoading">
                            <el-icon><Search /></el-icon>
                            预览块
                          </el-button>
                          <el-button text @click="resetSegmentSettings">重置</el-button>
                        </div>
                      </div>
                    </div>
                  </div>
                </el-collapse-transition>
              </div>

              <!-- 索引方式 - 可折叠下拉框 -->
              <div class="settings-block collapsible-block">
                <div class="block-title-row clickable" @click="toggleSection('indexMode')">
                  <span class="block-title">索引方式</span>
                  <el-icon class="collapse-icon" :class="{ expanded: expandedSections.indexMode }">
                    <ArrowDown />
                  </el-icon>
                </div>
                
                <el-collapse-transition>
                  <div v-show="expandedSections.indexMode" class="collapsible-content">
                    <div class="index-mode-cards">
                      <!-- 高质量模式 -->
                      <div 
                        class="mode-card quality-card" 
                        :class="{ active: createForm.indexMode === 'quality' }"
                        @click="createForm.indexMode = 'quality'"
                      >
                        <div class="card-header">
                          <div class="card-icon orange">
                            <el-icon><CirclePlus /></el-icon>
                          </div>
                          <div class="card-title-section">
                            <span class="card-title">高质量</span>
                            <el-tag type="primary" size="small">推荐</el-tag>
                          </div>
                        </div>
                        <div class="card-desc">
                          调用嵌入模型处理文档以实现更精确的检索，可以帮助LLM生成高质量的答案。
                        </div>
                      </div>

                      <!-- 经济模式 -->
                      <div 
                        class="mode-card economy-card" 
                        :class="{ active: createForm.indexMode === 'economy' }"
                        @click="createForm.indexMode = 'economy'"
                      >
                        <div class="card-header">
                          <div class="card-icon blue">
                            <el-icon><Coin /></el-icon>
                          </div>
                          <span class="card-title">经济</span>
                        </div>
                        <div class="card-desc">
                          每个数据块使用10个关键词进行检索，不会消耗任何tokens，但会以降低检索准确性为代价。
                        </div>
                      </div>
                    </div>

                    <!-- 警告信息 -->
                    <div class="warning-box">
                      <el-icon class="warning-icon"><Warning /></el-icon>
                      <span>使用高质量模式进行嵌入后，无法切换回经济模式。</span>
                    </div>
                  </div>
                </el-collapse-transition>
              </div>

              <!-- Embedding 模型 - 可折叠下拉框 -->
              <div class="settings-block collapsible-block">
                <div class="block-title-row clickable" @click="toggleSection('embedding')">
                  <span class="block-title">Embedding 模型</span>
                  <el-icon class="collapse-icon" :class="{ expanded: expandedSections.embedding }">
                    <ArrowDown />
                  </el-icon>
                </div>
                <el-collapse-transition>
                  <div v-show="expandedSections.embedding" class="collapsible-content">
                    <el-select v-model="createForm.embeddingModel" style="width: 100%" size="default">
                      <el-option :label="systemEmbeddingModel" :value="systemEmbeddingModel" />
                    </el-select>
                  </div>
                </el-collapse-transition>
              </div>

              <!-- 检索设置 - 可折叠下拉框 -->
              <div class="settings-block collapsible-block">
                <div class="block-title-row clickable" @click="toggleSection('retrieval')">
                  <span class="block-title">检索设置</span>
                  <el-icon class="collapse-icon" :class="{ expanded: expandedSections.retrieval }">
                    <ArrowDown />
                  </el-icon>
                </div>
                <el-collapse-transition>
                  <div v-show="expandedSections.retrieval" class="collapsible-content retrieval-settings-content">
                    <div class="retrieval-header-row">
                      <span class="retrieval-header-title">检索设置</span>
                      <span class="retrieval-header-link">了解更多关于检索方法。</span>
                    </div>
                
                <!-- 向量检索 -->
                <div 
                  class="retrieval-option-card" 
                  :class="{ active: createForm.retrievalMode === 'vector' }"
                  @click="createForm.retrievalMode = 'vector'"
                >
                  <div class="option-header">
                    <div class="option-icon purple">
                      <el-icon><Grid /></el-icon>
                    </div>
                    <span class="option-title">向量检索</span>
                  </div>
                  <div class="option-desc">通过生成查询嵌入并查询与其向量表示最相似的文本分段</div>
                  
                  <!-- 向量检索详细设置 - 只在向量检索模式下显示 -->
                  <template v-if="createForm.retrievalMode === 'vector'">
                    <div class="option-detail" @click.stop>
                      <div class="rerank-row">
                        <el-switch v-model="createForm.enableRerank" />
                        <span class="rerank-label">Rerank 模型</span>
                        <el-tooltip placement="top">
                          <template #content>
                            <div style="max-width: 250px;">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序</div>
                          </template>
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </div>
                      
                      <div v-if="createForm.enableRerank" class="rerank-model-row">
                        <el-select v-model="createForm.rerankModel" style="width: 100%" size="small">
                          <template #prefix>
                            <el-icon style="color: #409eff;"><Connection /></el-icon>
                          </template>
                          <el-option :label="systemRerankModel" :value="systemRerankModel" />
                        </el-select>
                      </div>
                      
                      <div class="params-row">
                        <div class="param-item">
                          <label class="param-label">
                            Top K
                            <el-tooltip placement="top">
                              <template #content>
                                <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                              </template>
                              <el-icon class="help-icon"><QuestionFilled /></el-icon>
                            </el-tooltip>
                          </label>
                          <div class="param-input-row">
                            <el-input-number v-model="createForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                            <el-slider v-model="createForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                          </div>
                        </div>
                        <div class="param-item">
                          <div class="param-label-row">
                            <el-checkbox v-model="createForm.enableScoreThreshold" size="small" />
                            <label class="param-label">
                              Score 阈值
                              <el-tooltip placement="top">
                                <template #content>
                                  <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                                </template>
                                <el-icon class="help-icon"><QuestionFilled /></el-icon>
                              </el-tooltip>
                            </label>
                          </div>
                          <div class="param-input-row">
                            <el-input-number 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" :precision="1" 
                              size="small" style="width: 90px"
                              :disabled="!createForm.enableScoreThreshold"
                              :controls="true"
                            />
                            <el-slider 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" 
                              style="flex: 1; margin-left: 12px;"
                              :disabled="!createForm.enableScoreThreshold"
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </template>
                </div>
                
                <!-- 全文检索 -->
                <div 
                  class="retrieval-option-card" 
                  :class="{ active: createForm.retrievalMode === 'fulltext' }"
                  @click="createForm.retrievalMode = 'fulltext'"
                >
                  <div class="option-header">
                    <div class="option-icon blue">
                      <el-icon><Document /></el-icon>
                    </div>
                    <span class="option-title">全文检索</span>
                  </div>
                  <div class="option-desc">索引文档中的所有词汇，从而允许用户查询任意词汇，并返回包含这些词汇的文本片段</div>
                  
                  <!-- 全文检索详细设置 - 只在全文检索模式下显示 -->
                  <template v-if="createForm.retrievalMode === 'fulltext'">
                    <div class="option-detail" @click.stop>
                      <div class="rerank-row">
                        <el-switch v-model="createForm.enableRerank" />
                        <span class="rerank-label">Rerank 模型</span>
                        <el-tooltip placement="top">
                          <template #content>
                            <div style="max-width: 250px;">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序</div>
                          </template>
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </div>
                      
                      <div v-if="createForm.enableRerank" class="rerank-model-row">
                        <el-select v-model="createForm.rerankModel" style="width: 100%" size="small">
                          <template #prefix>
                            <el-icon style="color: #409eff;"><Connection /></el-icon>
                          </template>
                          <el-option :label="systemRerankModel" :value="systemRerankModel" />
                        </el-select>
                      </div>
                      
                      <div class="params-row">
                        <div class="param-item">
                          <label class="param-label">
                            Top K
                            <el-tooltip placement="top">
                              <template #content>
                                <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                              </template>
                              <el-icon class="help-icon"><QuestionFilled /></el-icon>
                            </el-tooltip>
                          </label>
                          <div class="param-input-row">
                            <el-input-number v-model="createForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                            <el-slider v-model="createForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                          </div>
                        </div>
                        <div class="param-item">
                          <div class="param-label-row">
                            <el-checkbox v-model="createForm.enableScoreThreshold" size="small" />
                            <label class="param-label">
                              Score 阈值
                              <el-tooltip placement="top">
                                <template #content>
                                  <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                                </template>
                                <el-icon class="help-icon"><QuestionFilled /></el-icon>
                              </el-tooltip>
                            </label>
                          </div>
                          <div class="param-input-row">
                            <el-input-number 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" :precision="1" 
                              size="small" style="width: 90px"
                              :disabled="!createForm.enableScoreThreshold"
                              :controls="true"
                            />
                            <el-slider 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" 
                              style="flex: 1; margin-left: 12px;"
                              :disabled="!createForm.enableScoreThreshold"
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </template>
                </div>
                
                <!-- 混合检索 -->
                <div 
                  class="retrieval-option-card" 
                  :class="{ active: createForm.retrievalMode === 'hybrid' }"
                  @click="createForm.retrievalMode = 'hybrid'"
                >
                  <div class="option-header">
                    <div class="option-icon green">
                      <el-icon><Connection /></el-icon>
                    </div>
                    <span class="option-title">混合检索</span>
                    <el-tag size="small" type="primary" class="recommend-tag">推荐</el-tag>
                  </div>
                  <div class="option-desc">同时执行全文检索和向量检索，并应用重排序步骤，从两类查询结果中选择匹配用户问题的最佳结果。</div>
                  
                  <!-- 混合检索详细设置 - 只在混合检索模式下显示 -->
                  <template v-if="createForm.retrievalMode === 'hybrid'">
                    <div class="option-detail" @click.stop>
                      <!-- 权重设置 vs Rerank 模型选择 -->
                      <div class="hybrid-mode-selector">
                        <div 
                          class="hybrid-mode-card" 
                          :class="{ active: createForm.hybridMode === 'weight' }"
                          @click="createForm.hybridMode = 'weight'"
                        >
                          <div class="hybrid-mode-icon blue">
                            <el-icon><Setting /></el-icon>
                          </div>
                          <div class="hybrid-mode-content">
                            <div class="hybrid-mode-title">权重设置</div>
                            <div class="hybrid-mode-desc">通过调整分配的权重，重新排序策略确定是优先进行语义匹配还是关键字匹配。</div>
                          </div>
                          <el-radio v-model="createForm.hybridMode" label="weight" class="hybrid-mode-radio" />
                        </div>
                        <div 
                          class="hybrid-mode-card" 
                          :class="{ active: createForm.hybridMode === 'rerank' }"
                          @click="createForm.hybridMode = 'rerank'"
                        >
                          <div class="hybrid-mode-icon purple">
                            <el-icon><Grid /></el-icon>
                          </div>
                          <div class="hybrid-mode-content">
                            <div class="hybrid-mode-title">Rerank 模型</div>
                            <div class="hybrid-mode-desc">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序，从而改进语义排序的结果</div>
                          </div>
                          <el-radio v-model="createForm.hybridMode" label="rerank" class="hybrid-mode-radio" />
                        </div>
                      </div>
                      
                      <!-- Rerank 模型选择器 (仅在选择 rerank 模式时显示) -->
                      <div v-if="createForm.hybridMode === 'rerank'" class="rerank-model-row">
                        <el-select v-model="createForm.rerankModel" style="width: 100%" size="small">
                          <template #prefix>
                            <el-icon style="color: #409eff;"><Connection /></el-icon>
                          </template>
                          <el-option :label="systemRerankModel" :value="systemRerankModel" />
                        </el-select>
                      </div>
                      
                      <!-- 权重滑块 (仅在选择 weight 模式时显示) -->
                      <div v-if="createForm.hybridMode === 'weight'" class="weight-slider-section">
                        <el-slider 
                          v-model="createForm.semanticWeight" 
                          :min="0" :max="1" :step="0.1"
                          :format-tooltip="(val: number) => `语义: ${val.toFixed(1)}`"
                        />
                        <div class="weight-labels">
                          <span class="weight-label semantic">语义 {{ createForm.semanticWeight.toFixed(1) }}</span>
                          <span class="weight-label keyword">{{ (1 - createForm.semanticWeight).toFixed(1) }} 关键词</span>
                        </div>
                      </div>
                      
                      <div class="params-row">
                        <div class="param-item">
                          <label class="param-label">
                            Top K
                            <el-tooltip placement="top">
                              <template #content>
                                <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                              </template>
                              <el-icon class="help-icon"><QuestionFilled /></el-icon>
                            </el-tooltip>
                          </label>
                          <div class="param-input-row">
                            <el-input-number v-model="createForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                            <el-slider v-model="createForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                          </div>
                        </div>
                        <div class="param-item">
                          <div class="param-label-row">
                            <el-checkbox v-model="createForm.enableScoreThreshold" size="small" />
                            <label class="param-label">
                              Score 阈值
                              <el-tooltip placement="top">
                                <template #content>
                                  <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                                </template>
                                <el-icon class="help-icon"><QuestionFilled /></el-icon>
                              </el-tooltip>
                            </label>
                          </div>
                          <div class="param-input-row">
                            <el-input-number 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" :precision="1" 
                              size="small" style="width: 90px"
                              :disabled="!createForm.enableScoreThreshold"
                              :controls="true"
                            />
                            <el-slider 
                              v-model="createForm.scoreThreshold" 
                              :min="0" :max="1" :step="0.1" 
                              style="flex: 1; margin-left: 12px;"
                              :disabled="!createForm.enableScoreThreshold"
                            />
                          </div>
                        </div>
                      </div>
                    </div>
                  </template>
                </div>
                  </div>
                </el-collapse-transition>
              </div>
            </div>

            <!-- 右侧：预览区域 -->
            <div class="segment-preview-panel">
              <!-- 预览设置 - 可折叠下拉框 -->
              <div class="settings-block collapsible-block">
                <div class="block-title-row clickable" @click="toggleSection('preview')">
                  <span class="block-title">预览</span>
                  <el-icon class="collapse-icon" :class="{ expanded: expandedSections.preview }">
                    <ArrowDown />
                  </el-icon>
                </div>
                <el-collapse-transition>
                  <div v-show="expandedSections.preview" class="collapsible-content">
                    <div class="preview-file-row" v-if="uploadedFiles.length > 0">
                      <el-select 
                        v-model="selectedPreviewFile" 
                        placeholder="选择文件预览" 
                        size="default"
                        style="width: 100%"
                        class="preview-file-select"
                        @change="onPreviewFileChange"
                      >
                        <el-option 
                          v-for="(file, index) in uploadedFiles" 
                          :key="index" 
                          :label="file.name" 
                          :value="index"
                        />
                      </el-select>
                      <span class="file-count-text">{{ uploadedFiles.length }} 个文件</span>
                    </div>
                    <div v-else class="no-file-hint">
                      请先上传文件
                    </div>
                  </div>
                </el-collapse-transition>
              </div>
              
              <div class="preview-content-box">
                <div v-if="previewLoading" class="preview-loading-state">
                  <el-icon class="is-loading"><Loading /></el-icon>
                  <span>正在生成预览...</span>
                </div>
                <div v-else-if="segmentPreviewList.length > 0" class="preview-segments-list">
                  <div 
                    v-for="(segment, index) in segmentPreviewList" 
                    :key="index" 
                    class="preview-segment-item"
                  >
                    <div class="segment-item-header">
                      <span class="segment-num">#Chunk-{{ index + 1 }}</span>
                      <span class="segment-len">{{ segment.char_count }} chars · {{ segment.token_count || Math.round(segment.char_count * 0.5) }} tokens</span>
                    </div>
                    <div v-if="segment.title" class="segment-item-title">{{ segment.title }}</div>
                    <div class="segment-item-content">{{ segment.content }}</div>
                  </div>
                </div>
                <div v-else class="preview-empty-state">
                  <el-icon class="empty-icon"><Document /></el-icon>
                  <p>点击左侧"预览块"按钮可预览分段效果</p>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部按钮区域 -->
          <div class="segment-footer">
            <el-button 
              class="prev-btn"
              @click="prevStep"
            >
              <el-icon><ArrowLeft /></el-icon>
              上一步
            </el-button>
            <el-button 
              class="save-btn"
              @click="nextStep"
            >
              保存并处理
            </el-button>
          </div>
        </div>

        <!-- 步骤3: 执行处理 -->
        <div v-if="currentStep === 2" class="step-content step-content-process">
          <div class="process-page-layout">
            <!-- 左侧主内容区 -->
            <div class="process-main-content">
              <!-- 标题区域 -->
              <div class="process-header">
                <div class="header-icon">
                  <span class="rocket-icon">🚀</span>
                </div>
                <div class="header-text">
                  <h2 class="process-title">知识库已创建</h2>
                  <p class="process-subtitle">我们自动为该知识库创建了一个名称，现在可以随时修改</p>
                </div>
              </div>

              <!-- 知识库名称输入 -->
              <div class="kb-name-section">
                <div class="section-label">
                  <el-icon class="label-icon"><Folder /></el-icon>
                  <span>知识库名称</span>
                </div>
                <el-input 
                  v-model="processForm.kbName" 
                  placeholder="请输入知识库名称"
                  size="large"
                  class="kb-name-input"
                />
              </div>

              <!-- 嵌入处理中 -->
              <div class="embedding-section">
                <div class="section-header">
                  <el-icon class="loading-icon is-loading" v-if="isProcessing"><Loading /></el-icon>
                  <el-icon class="check-icon" v-else><CircleCheck /></el-icon>
                  <span>{{ isProcessing ? '嵌入处理中...' : '嵌入处理完成' }}</span>
                </div>
                
                <!-- 向量化状态消息 -->
                <div v-if="vectorizeStatusMessage" class="vectorize-status-message" :class="{ 
                  error: vectorizeStatusMessage.includes('失败') || vectorizeStatusMessage.includes('超时'),
                  success: vectorizeCompleted && !vectorizeStatusMessage.includes('失败') && !vectorizeStatusMessage.includes('超时')
                }">
                  <el-icon v-if="vectorizeStatusMessage.includes('失败') || vectorizeStatusMessage.includes('超时')"><WarningFilled /></el-icon>
                  <el-icon v-else-if="vectorizeCompleted" class="success-icon"><CircleCheck /></el-icon>
                  <el-icon v-else class="is-loading"><Loading /></el-icon>
                  <span>{{ vectorizeStatusMessage }}</span>
                </div>
                
                <!-- 文件处理列表 -->
                <div class="file-process-list">
                  <div 
                    v-for="(file, index) in uploadedFiles" 
                    :key="index"
                    class="file-process-item"
                    :class="{ completed: fileProgressList[index] === 100 }"
                  >
                    <div class="file-info">
                      <el-icon class="file-type-icon" :class="getFileIconClass(file.name)">
                        <Document />
                      </el-icon>
                      <span class="file-name">{{ file.name }}</span>
                    </div>
                    <div class="file-progress">
                      <el-progress 
                        v-if="fileProgressList[index] < 100"
                        :percentage="fileProgressList[index]" 
                        :show-text="true"
                        :stroke-width="6"
                        color="#4285f4"
                        :format="(p: number) => `${Math.round(p)}%`"
                      />
                      <el-icon v-else class="completed-icon"><CircleCheck /></el-icon>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 处理结果统计 -->
              <div class="process-stats">
                <div class="stat-row">
                  <span class="stat-label">分段模式</span>
                  <span class="stat-value">{{ createForm.segmentMode === 'general' ? '自定义' : '父子分段' }}</span>
                </div>
                <div class="stat-row">
                  <span class="stat-label">段文件长度</span>
                  <span class="stat-value">{{ createForm.maxSegmentLength }}</span>
                </div>
                <div class="stat-row">
                  <span class="stat-label">文本预处理规则</span>
                  <span class="stat-value">
                    {{ getPreprocessRules() }}
                  </span>
                </div>
                <div class="stat-row">
                  <span class="stat-label">索引方式</span>
                  <span class="stat-value">
                    <span class="index-badge" :class="createForm.indexMode">
                      {{ createForm.indexMode === 'quality' ? '高质量' : '经济' }}
                    </span>
                  </span>
                </div>
                <div class="stat-row">
                  <span class="stat-label">检索设置</span>
                  <span class="stat-value">
                    <span class="retrieval-badge">
                      {{ getRetrievalModeText() }}
                    </span>
                  </span>
                </div>
              </div>

              <!-- 底部按钮 -->
              <div class="process-actions">
                <el-button class="api-btn" @click="showApiDialog">
                  <el-icon><Document /></el-icon>
                  Access the API
                </el-button>
                <el-button type="primary" class="goto-btn" @click="confirmVectorizeComplete">
                  保存并前往文档
                  <el-icon><ArrowRight /></el-icon>
                </el-button>
              </div>
            </div>

            <!-- 右侧提示区 -->
            <div class="process-sidebar">
              <div class="sidebar-card">
                <div class="card-icon">
                  <el-icon><Document /></el-icon>
                </div>
                <h3 class="card-title">接下来做什么</h3>
                <p class="card-desc">
                  在文档嵌入完成后处理后，知识库便可在应用内作为上下文使用。你可以在聊天助手应用编排中关联上下文设置，你也可以直接创建 ChatAPI 应用与知识库关联。
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 底部按钮 -->
      <div class="wizard-footer" v-if="!(currentStep === 0 && createForm.sourceType === 'file') && currentStep !== 1 && currentStep !== 2">
        <el-button v-if="currentStep > 0" @click="prevStep">上一步</el-button>
        <el-button 
          v-if="currentStep < wizardSteps.length - 1" 
          type="primary" 
          @click="nextStep"
          :disabled="!canProceed"
        >
          下一步
          <el-icon class="arrow-icon"><ArrowRight /></el-icon>
        </el-button>
        <el-button 
          v-if="currentStep === wizardSteps.length - 1" 
          type="primary" 
          @click="finishCreate"
        >
          完成
        </el-button>
      </div>
    </div>

    <!-- 知识库卡片列表视图 -->
    <div v-else-if="!selectedKnowledgeBase" class="knowledge-list-view">
      <div class="page-header">
        <div class="header-left">
          <h1 class="page-title">知识库</h1>
          <span class="page-subtitle">管理您的知识库集合</span>
        </div>
        <div class="header-right">
          <el-button type="primary" @click="startCreateWizard">
            <el-icon><Plus /></el-icon>
            创建知识库
          </el-button>
        </div>
      </div>

      <div class="knowledge-cards-grid">
        <div class="knowledge-card create-card" @click="startCreateWizard">
          <div class="card-icon create-icon">
            <el-icon><Plus /></el-icon>
          </div>
          <div class="card-title">创建知识库</div>
          <div class="card-desc">添加新的知识库来组织您的文档</div>
        </div>

        <draggable
          v-model="knowledgeBases"
          item-key="id"
          class="kb-draggable-container"
          ghost-class="kb-ghost"
          drag-class="kb-drag"
          :animation="200"
          @end="onDragEnd"
        >
          <template #item="{ element: kb, index }">
            <div 
              v-show="isKbInCurrentPage(index)"
              class="knowledge-card"
              @click="selectKnowledgeBase(kb)"
            >
          <div class="card-icon" :style="{ backgroundColor: kb.color || '#4285f4' }">
            <el-icon><Folder /></el-icon>
          </div>
          <div class="card-title">{{ kb.name }}</div>
          <div class="card-stats">
            <span class="stat-item">{{ kb.documentCount }} 个文档</span>
            <span class="stat-divider">·</span>
            <span class="stat-item">{{ kb.vectorCount }} 个向量</span>
          </div>
          <div class="card-desc">{{ kb.description || '暂无描述' }}</div>
          <!-- 标签区域 - 有标签时显示，无标签时悬停显示 -->
          <div class="card-tags-section" :class="{ 'has-tags': getKbTags(kb.id).length > 0 }" @click.stop>
            <el-popover
              :visible="activeTagPopover === kb.id"
              placement="bottom-start"
              :width="280"
              trigger="click"
              popper-class="tag-popover"
              @show="onTagPopoverShow(kb)"
              @hide="activeTagPopover = null"
            >
              <template #reference>
                <div class="tag-trigger" @click.stop="toggleTagPopover(kb.id)">
                  <el-icon class="tag-icon"><CollectionTag /></el-icon>
                  <span v-if="getKbTags(kb.id).length === 0" class="tag-placeholder">添加标签</span>
                  <span v-else class="tag-name">{{ getKbTags(kb.id).join(', ') }}</span>
                </div>
              </template>
              <!-- 标签下拉面板 -->
              <div class="tag-panel" @click.stop>
                <div class="tag-search">
                  <el-input
                    v-model="tagSearchQuery"
                    placeholder="搜索或者创建"
                    :prefix-icon="Search"
                    size="default"
                    clearable
                    @keyup.enter="createTagFromSearch(kb.id)"
                  />
                </div>
                <div class="tag-list">
                  <template v-if="filteredTags.length > 0">
                    <div 
                      v-for="tag in filteredTags" 
                      :key="tag.id" 
                      class="tag-item"
                      @click="toggleKbTag(kb.id, tag.name)"
                    >
                      <el-checkbox :model-value="isTagSelected(kb.id, tag.name)" />
                      <span class="tag-item-name">{{ tag.name }}</span>
                    </div>
                  </template>
                  <div v-else class="tag-empty">
                    <el-icon><CollectionTag /></el-icon>
                    <span>没有标签</span>
                  </div>
                </div>
                <div class="tag-footer" @click="openManageTagsDialog">
                  <el-icon><CollectionTag /></el-icon>
                  <span>管理标签</span>
                </div>
              </div>
            </el-popover>
          </div>
          <!-- 三点菜单 - 固定在卡片右下角 -->
          <el-dropdown trigger="click" @command="(cmd: string) => handleKbCommand(cmd, kb)" class="card-more-dropdown" @click.stop>
            <div class="more-btn" @click.stop>
              <el-icon><MoreFilled /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  <span>设置</span>
                </el-dropdown-item>
                <el-dropdown-item command="delete" divided>
                  <span class="delete-text"><el-icon><Delete /></el-icon>删除</span>
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <div class="card-footer">
            <span class="update-time">更新于 {{ formatRelativeTime(kb.updatedAt) }}</span>
            <!-- 向量化状态显示 -->
            <span class="vectorize-status" :class="getVectorizeStatusClass(kb)">
              <template v-if="kbVectorizeStatus[kb.id]?.status === 'processing'">
                <el-icon class="status-icon is-loading"><Loading /></el-icon>
                <span class="status-text">正在向量化 {{ kbVectorizeStatus[kb.id]?.processed || 0 }}/{{ kbVectorizeStatus[kb.id]?.total || 0 }}</span>
              </template>
              <template v-else-if="kb.vectorCount > 0 && kb.vectorCount >= kb.documentCount">
                <el-icon class="status-icon success"><CircleCheck /></el-icon>
                <span class="status-text">已向量化</span>
              </template>
              <template v-else-if="kb.vectorCount > 0 && kb.vectorCount < kb.documentCount">
                <el-icon class="status-icon warning"><Warning /></el-icon>
                <span class="status-text">部分向量化 {{ kb.vectorCount }}/{{ kb.documentCount }}</span>
              </template>
              <template v-else>
                <el-icon class="status-icon pending"><Clock /></el-icon>
                <span class="status-text">待向量化</span>
              </template>
            </span>
          </div>
        </div>
          </template>
        </draggable>
      </div>
      
      <!-- 知识库列表分页 -->
      <div class="kb-pagination-wrapper" v-if="kbTotal > 0">
        <el-pagination
          v-model:current-page="kbCurrentPage"
          v-model:page-size="kbPageSize"
          :page-sizes="kbPageSizes"
          :total="kbTotal"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleKbSizeChange"
          @current-change="handleKbPageChange"
        />
      </div>
    </div>

    <!-- 知识库详情视图 -->
    <div v-else class="knowledge-detail-view">
      <el-card class="header-card">
        <div class="header-actions">
          <div class="title-section">
            <el-button text @click="backToList" class="back-btn">
              <el-icon><ArrowLeft /></el-icon>
              返回
            </el-button>
            <el-divider direction="vertical" />
            <div class="kb-icon" :style="{ backgroundColor: selectedKnowledgeBase.color || '#4285f4' }">
              <el-icon><Folder /></el-icon>
            </div>
            <span class="page-title">{{ selectedKnowledgeBase.name }}</span>
            <el-tag type="info" size="large">{{ documents.length }} 条记录</el-tag>
          </div>
          <div class="action-buttons">
            <el-button @click="openMetadataDialog">
              <el-icon><Edit /></el-icon>
              元数据
            </el-button>
            <el-button @click="openRecallTest">
              <el-icon><Aim /></el-icon>
              召回测试
            </el-button>
            <el-button @click="openAdvancedSettings">
              <el-icon><Setting /></el-icon>
              检索设置
            </el-button>
             <el-button type="primary" @click="openAddFile">
              <el-icon><UploadFilled /></el-icon>
              添加文件
            </el-button>
          </div>
        </div>

        <div class="filters">
          <el-select v-model="filters.source_type" placeholder="来源类型" clearable style="width: 150px" @change="loadDocuments">
            <el-option label="全部" value="" />
            <el-option label="URL爬取" value="crawler" />
            <el-option label="全网检索" value="web_search" />
          </el-select>
          <el-input v-model="filters.search" placeholder="搜索文档标题" clearable style="width: 200px" @change="loadDocuments">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </div>
      </el-card>

      <el-card class="table-card">
        <div class="excel-table-wrapper">
          <table class="excel-table">
            <thead>
              <tr>
                <th class="col-checkbox">
                  <el-checkbox 
                    :model-value="isAllSelected" 
                    :indeterminate="isIndeterminate"
                    @change="toggleSelectAll"
                  />
                </th>
                <th class="col-title">标题</th>
                <th class="col-url">文档链接</th>
                <th class="col-site">来源站点</th>
                <th class="col-publish">发布时间</th>
                <th class="col-time">入库时间</th>
                <th class="col-source">来源</th>
                <th class="col-status">状态</th>
                <th class="col-actions">操作</th>
              </tr>
            </thead>
            <tbody v-if="!loading && paginatedDocuments.length > 0">
              <tr v-for="doc in paginatedDocuments" :key="doc.id" class="data-row">
                <td class="col-checkbox">
                  <el-checkbox 
                    :model-value="selectedDocIds.includes(doc.id)"
                    @change="toggleSelectDoc(doc.id)"
                  />
                </td>
                <td class="col-title">
                  <div class="title-cell">
                    <span class="title-text" :title="doc.title">{{ doc.title }}</span>
                    <el-popover
                      :visible="editingDocId === doc.id"
                      placement="top"
                      :width="350"
                      trigger="click"
                    >
                      <template #reference>
                        <span class="edit-icon-wrapper" @click.stop="startEditTitle(doc)">
                          <el-icon class="edit-icon"><Edit /></el-icon>
                        </span>
                      </template>
                      <div class="rename-popover">
                        <div class="rename-title">重命名</div>
                        <el-input 
                          v-model="editingDocTitle" 
                          size="default"
                          @keyup.enter="saveDocTitle(doc)"
                          @keyup.escape="cancelEditTitle"
                          ref="titleInputRef"
                        />
                        <div class="rename-actions">
                          <el-button @click="cancelEditTitle">取消</el-button>
                          <el-button text class="confirm-btn" @click="saveDocTitle(doc)">确定</el-button>
                        </div>
                      </div>
                    </el-popover>
                  </div>
                </td>
                <td class="col-url" @click="openDocumentUrl(doc)" :title="doc.source_url"><span class="url-text">{{ doc.source_url }}</span></td>
                <td class="col-site"><span class="site-text">{{ extractDomain(doc.source_url) }}</span></td>
                <td class="col-publish"><span class="time-text">{{ doc.publish_date ? formatDateTime(doc.publish_date) : '-' }}</span></td>
                <td class="col-time"><span class="time-text">{{ formatDateTime(doc.crawl_date) }}</span></td>
                <td class="col-source"><el-tag :type="getSourceTypeTag(doc.source_type)" size="small">{{ getSourceTypeLabel(doc.source_type) }}</el-tag></td>
                <td class="col-status">
                  <span class="status-indicator" :class="getDocVectorStatus(doc).class">
                    <span class="status-dot"></span>
                    <span class="status-text">{{ getDocVectorStatus(doc).text }}</span>
                  </span>
                </td>
                <td class="col-actions">
                  <div class="action-buttons-row">
                    <el-switch 
                      size="small" 
                      :model-value="!isDocDisabled(doc.id)"
                      @change="toggleDocEnabled(doc.id)"
                    />
                    <span class="action-divider"></span>
                    <el-button 
                      text 
                      class="action-icon-btn" 
                      :style="{ color: isDocDisabled(doc.id) ? '#c0c4cc' : '#409eff' }"
                      :disabled="isDocDisabled(doc.id)"
                      @click="previewDocument(doc)"
                    >
                      <el-icon :style="{ color: isDocDisabled(doc.id) ? '#c0c4cc' : '#409eff' }"><Setting /></el-icon>
                    </el-button>
                    <el-dropdown trigger="click" @command="(cmd: string) => handleDocAction(cmd, doc)">
                      <el-button 
                        text 
                        class="action-icon-btn" 
                        :style="{ color: isDocDisabled(doc.id) ? '#c0c4cc' : '#409eff' }"
                      >
                        <el-icon :style="{ color: isDocDisabled(doc.id) ? '#c0c4cc' : '#409eff' }"><MoreFilled /></el-icon>
                      </el-button>
                      <template #dropdown>
                        <el-dropdown-menu>
                          <el-dropdown-item command="view">查看详情</el-dropdown-item>
                          <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
                        </el-dropdown-menu>
                      </template>
                    </el-dropdown>
                  </div>
                </td>
              </tr>
            </tbody>
            <tbody v-else-if="loading">
              <tr><td colspan="9" class="loading-cell"><el-icon class="is-loading"><Loading /></el-icon><span>加载中...</span></td></tr>
            </tbody>
            <tbody v-else>
              <tr><td colspan="9" class="empty-cell"><el-empty description="暂无数据" /></td></tr>
            </tbody>
          </table>
        </div>
        
        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[10, 20, 50, 100]"
            :total="documents.length"
            :pager-count="7"
            background
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </div>
      </el-card>
      
      <!-- 批量操作栏 -->
      <transition name="slide-up">
        <div v-if="selectedDocIds.length > 0" class="batch-action-bar">
          <div class="batch-action-content">
            <span class="selected-count">
              <el-icon><CircleCheck /></el-icon>
              已选择 {{ selectedDocIds.length }}
            </span>
            <div class="action-buttons">
              <el-button size="small" @click="batchEnable">
                <el-icon><CirclePlus /></el-icon>
                启用
              </el-button>
              <el-button size="small" @click="batchDisable">
                <el-icon><CircleClose /></el-icon>
                禁用
              </el-button>
              <el-button size="small" @click="openMetadataDialog">
                <el-icon><Document /></el-icon>
                元数据
              </el-button>
              <el-button size="small" @click="batchArchive">
                <el-icon><Folder /></el-icon>
                归档
              </el-button>
              <el-button size="small" type="danger" @click="batchDelete">
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
              <el-button size="small" @click="clearSelection">
                取消
              </el-button>
            </div>
          </div>
        </div>
      </transition>
    </div>

    <!-- 召回测试对话框 -->
    <el-dialog v-model="recallTestDialogVisible" title="召回测试" width="1000px" top="8vh" class="recall-test-dialog">
      <div class="recall-layout">
        <!-- 左侧面板：输入与历史 -->
        <div class="recall-left-panel">
          <div class="source-input-card">
            <div class="input-card-header">
               <span class="header-label">源文本</span>
               <el-button class="settings-trigger-btn" text bg size="small" @click="openRecallSettings">
                  <el-icon class="btn-icon-left">
                     <Grid v-if="recallForm.retrievalMode === 'vector'" />
                     <Document v-else-if="recallForm.retrievalMode === 'fulltext'" />
                     <Connection v-else />
                  </el-icon>
                  <span class="btn-text">{{ recallForm.retrievalMode === 'vector' ? '向量检索' : (recallForm.retrievalMode === 'fulltext' ? '全文检索' : '混合检索') }}</span>
                  <el-icon class="btn-icon-right"><Setting /></el-icon>
               </el-button>
            </div>
            <el-input 
              v-model="recallForm.query" 
              type="textarea" 
              :rows="8" 
              placeholder="请输入文本，建议使用简短的陈述句。" 
              resize="none"
              class="custom-textarea"
            />
            <div class="input-footer">
              <span class="char-count">{{ recallForm.query.length }}/200</span>
              <el-button type="primary" size="small" class="test-btn" :loading="recallLoading" @click="runRecallTest">
                测试
              </el-button>
            </div>
          </div>

          <!-- 历史记录列表 -->
          <div class="history-section">
             <div class="section-title">记录</div>
             <div class="history-table-header">
                <span class="col-source">数据源</span>
                <span class="col-text">文本</span>
                <span class="col-time">时间</span>
             </div>
             <div class="history-list-body">
                <el-empty v-if="recallHistory.length === 0" description="暂无历史记录" :image-size="60" />
                <div v-else v-for="item in recallHistory" :key="item.id" class="history-item" @click="recallForm.query = item.query_text">
                   <span class="col-source"><el-icon><Connection /></el-icon> Retrieval Test</span>
                   <span class="col-text" :title="item.query_text">{{ item.query_text }}</span>
                   <span class="col-time">{{ formatDateTime(item.created_at) }}</span>
                </div>
             </div>
          </div>
        </div>

        <!-- 右侧面板：结果展示 -->
        <div class="recall-right-panel">
           <div v-if="!recallLoading && recallResults.length === 0" class="empty-result-state">
              <el-icon class="empty-icon"><Aim /></el-icon>
              <div class="empty-text">召回测试结果将展示在这里</div>
           </div>
           
           <div v-else class="results-container">
              <div v-if="recallLoading" class="loading-state">
                  <el-icon class="is-loading"><Loading /></el-icon> 正在检索...
              </div>
              <div v-else class="results-list">
                 <div class="results-header">检索结果 ({{ recallResults.length }})</div>
                 <div v-for="(result, idx) in recallResults" :key="idx" class="result-card-item">
                    <div class="result-card-header">
                       <el-tag size="small" :type="result.score > 0.7 ? 'success' : 'warning'">{{ (result.score * 100).toFixed(1) }}%</el-tag>
                       <span class="result-title">{{ result.document_title }}</span>
                    </div>
                    <div class="result-content">{{ result.content }}</div>
                    <div class="result-meta">
                       <span class="meta-item">ID: {{ result.document_id }}</span>
                       <span class="meta-item">字数: {{ result.content?.length || 0 }}</span>
                    </div>
                 </div>
              </div>
           </div>
        </div>
      </div>
    </el-dialog>

    <!-- 召回测试检索设置对话框 -->
    <el-dialog v-model="recallSettingsDialogVisible" title="检索设置" width="640px" append-to-body class="recall-settings-dialog">
      <div class="dialog-settings-container" style="padding: 0 4px;">
        <div class="retrieval-headers" style="margin-bottom: 16px;">
           <div class="retrieval-header-link" style="color: #409eff; font-size: 12px; cursor: pointer;">了解更多关于检索方法。</div>
        </div>

        <!-- 向量检索 -->
        <div 
          class="retrieval-option-card" 
          :class="{ active: tempRecallForm.retrievalMode === 'vector' }"
          @click="tempRecallForm.retrievalMode = 'vector'"
        >
          <div class="option-header">
            <div class="option-icon purple">
              <el-icon><Grid /></el-icon>
            </div>
            <span class="option-title">向量检索</span>
          </div>
          <div class="option-desc">通过生成查询嵌入并查询与其向量表示最相似的文本分段</div>
          
          <template v-if="tempRecallForm.retrievalMode === 'vector'">
            <div class="option-detail" @click.stop>
              <div class="rerank-row">
                <el-switch v-model="tempRecallForm.enableRerank" />
                <span class="rerank-label">Rerank 模型</span>
                <el-tooltip placement="top" content="重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序">
                  <el-icon class="help-icon"><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
              
              <div v-if="tempRecallForm.enableRerank" class="rerank-model-row">
                <el-select v-model="tempRecallForm.rerankModel" style="width: 100%" size="small">
                  <template #prefix><el-icon style="color: #409eff;"><Connection /></el-icon></template>
                  <el-option :label="systemRerankModel" :value="systemRerankModel" />
                </el-select>
              </div>
              
              <div class="params-row">
                <div class="param-item">
                  <label class="param-label">Top K</label>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                    <el-slider v-model="tempRecallForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                  </div>
                </div>
                <div class="param-item">
                  <div class="param-label-row">
                    <el-checkbox v-model="tempRecallForm.enableScoreThreshold" size="small" />
                    <label class="param-label">Score 阈值</label>
                  </div>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" :precision="1" size="small" style="width: 90px" :disabled="!tempRecallForm.enableScoreThreshold" :controls="true" />
                    <el-slider v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" style="flex: 1; margin-left: 12px;" :disabled="!tempRecallForm.enableScoreThreshold" />
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>
        
        <!-- 全文检索 -->
        <div 
          class="retrieval-option-card" 
          :class="{ active: tempRecallForm.retrievalMode === 'fulltext' }"
          @click="tempRecallForm.retrievalMode = 'fulltext'"
        >
          <div class="option-header">
            <div class="option-icon blue">
              <el-icon><Document /></el-icon>
            </div>
            <span class="option-title">全文检索</span>
          </div>
          <div class="option-desc">索引文档中的所有词汇，从而允许用户查询任意词汇，并返回包含这些词汇的文本片段</div>
          
          <template v-if="tempRecallForm.retrievalMode === 'fulltext'">
            <div class="option-detail" @click.stop>
               <div class="rerank-row">
                <el-switch v-model="tempRecallForm.enableRerank" />
                <span class="rerank-label">Rerank 模型</span>
                <el-tooltip placement="top" content="重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序">
                  <el-icon class="help-icon"><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
              
              <div v-if="tempRecallForm.enableRerank" class="rerank-model-row">
                <el-select v-model="tempRecallForm.rerankModel" style="width: 100%" size="small">
                  <template #prefix><el-icon style="color: #409eff;"><Connection /></el-icon></template>
                  <el-option :label="systemRerankModel" :value="systemRerankModel" />
                </el-select>
              </div>

               <div class="params-row">
                <div class="param-item">
                  <label class="param-label">Top K</label>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                    <el-slider v-model="tempRecallForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                  </div>
                </div>
                <div class="param-item">
                  <div class="param-label-row">
                    <el-checkbox v-model="tempRecallForm.enableScoreThreshold" size="small" />
                    <label class="param-label">Score 阈值</label>
                  </div>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" :precision="1" size="small" style="width: 90px" :disabled="!tempRecallForm.enableScoreThreshold" :controls="true" />
                    <el-slider v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" style="flex: 1; margin-left: 12px;" :disabled="!tempRecallForm.enableScoreThreshold" />
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>
        
        <!-- 混合检索 -->
        <div 
          class="retrieval-option-card" 
          :class="{ active: tempRecallForm.retrievalMode === 'hybrid' }"
          @click="tempRecallForm.retrievalMode = 'hybrid'"
        >
          <div class="option-header">
            <div class="option-icon green">
              <el-icon><Connection /></el-icon>
            </div>
            <span class="option-title">混合检索</span>
            <el-tag size="small" type="primary" class="recommend-tag">推荐</el-tag>
          </div>
          <div class="option-desc">同时执行全文检索和向量检索，并应用重排序步骤，从两类查询结果中选择匹配用户问题的最佳结果。</div>
          
          <template v-if="tempRecallForm.retrievalMode === 'hybrid'">
            <div class="option-detail" @click.stop>
              <div class="hybrid-mode-selector">
                <div 
                  class="hybrid-mode-card" 
                  :class="{ active: tempRecallForm.hybridMode === 'weight' }"
                  @click="tempRecallForm.hybridMode = 'weight'"
                >
                  <div class="hybrid-mode-icon blue"><el-icon><Setting /></el-icon></div>
                  <div class="hybrid-mode-content">
                    <div class="hybrid-mode-title">权重设置</div>
                    <div class="hybrid-mode-desc">通过调整分配的权重，重新排序策略确定是优先进行语义匹配还是关键字匹配。</div>
                  </div>
                  <el-radio v-model="tempRecallForm.hybridMode" label="weight" class="hybrid-mode-radio" />
                </div>
                <div 
                  class="hybrid-mode-card" 
                  :class="{ active: tempRecallForm.hybridMode === 'rerank' }"
                  @click="tempRecallForm.hybridMode = 'rerank'"
                >
                  <div class="hybrid-mode-icon purple"><el-icon><Grid /></el-icon></div>
                  <div class="hybrid-mode-content">
                    <div class="hybrid-mode-title">Rerank 模型</div>
                    <div class="hybrid-mode-desc">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序，从而改进语义排序的结果</div>
                  </div>
                  <el-radio v-model="tempRecallForm.hybridMode" label="rerank" class="hybrid-mode-radio" />
                </div>
              </div>
              
              <div v-if="tempRecallForm.hybridMode === 'rerank'" class="rerank-model-row">
                <el-select v-model="tempRecallForm.rerankModel" style="width: 100%" size="small">
                  <template #prefix><el-icon style="color: #409eff;"><Connection /></el-icon></template>
                  <el-option :label="systemRerankModel" :value="systemRerankModel" />
                </el-select>
              </div>
              
              <div v-if="tempRecallForm.hybridMode === 'weight'" class="weight-slider-section">
                <el-slider 
                  v-model="tempRecallForm.semanticWeight" 
                  :min="0" :max="1" :step="0.1"
                  :format-tooltip="(val: number) => `语义: ${val.toFixed(1)}`"
                />
                <div class="weight-labels">
                  <span class="weight-label semantic">语义 {{ tempRecallForm.semanticWeight.toFixed(1) }}</span>
                  <span class="weight-label keyword">{{ (1 - tempRecallForm.semanticWeight).toFixed(1) }} 关键词</span>
                </div>
              </div>
              
              <div class="params-row">
                <div class="param-item">
                  <label class="param-label">Top K</label>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                    <el-slider v-model="tempRecallForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                  </div>
                </div>
                <div class="param-item">
                  <div class="param-label-row">
                    <el-checkbox v-model="tempRecallForm.enableScoreThreshold" size="small" />
                    <label class="param-label">Score 阈值</label>
                  </div>
                  <div class="param-input-row">
                    <el-input-number v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" :precision="1" size="small" style="width: 90px" :disabled="!tempRecallForm.enableScoreThreshold" :controls="true" />
                    <el-slider v-model="tempRecallForm.scoreThreshold" :min="0" :max="1" :step="0.1" style="flex: 1; margin-left: 12px;" :disabled="!tempRecallForm.enableScoreThreshold" />
                  </div>
                </div>
              </div>
            </div>
          </template>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="recallSettingsDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveRecallSettings">保存</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 知识库设置对话框 -->
    <el-dialog v-model="advancedSettingsDialogVisible" title="知识库设置" width="800px" class="kb-settings-dialog">
      <div class="dialog-settings-container" style="height: 600px; overflow-y: auto; padding: 0 4px;">
        
        <!-- 1. 分段设置 -->
        <div class="settings-block collapsible-block">
          <div class="block-title-row clickable" @click="toggleDialogSection('segmentSettings')">
            <span class="block-title">分段设置</span>
            <el-icon class="collapse-icon" :class="{ expanded: dialogExpandedSections.segmentSettings }">
              <ArrowDown />
            </el-icon>
          </div>
          <el-collapse-transition>
            <div v-show="dialogExpandedSections.segmentSettings" class="segment-settings-content">
            <!-- 通用模式 - 整体蓝色边框 -->
            <div 
              class="mode-container general-mode" 
              :class="{ active: advancedSettingsForm.segmentMode === 'general' }"
              @click="advancedSettingsForm.segmentMode = 'general'"
            >
              <!-- 标题行 -->
              <div class="mode-header">
                <div class="mode-icon blue">
                  <el-icon><Setting /></el-icon>
                </div>
                <div class="mode-info">
                  <span class="mode-name">通用</span>
                  <span class="mode-desc-text">通用文本分块模式，检索和召回的块是相同的</span>
                </div>
              </div>

              <!-- 通用模式设置内容 - 选中时显示 -->
              <div v-if="advancedSettingsForm.segmentMode === 'general'" class="mode-content" @click.stop>
                <!-- 三列输入 -->
                <div class="segment-inputs-row">
                  <div class="segment-input-item">
                    <label class="input-label">
                      分段标识符 
                      <el-tooltip content="用于分割文本的标识符，如换行符 \n\n" placement="top">
                        <el-icon class="help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </label>
                    <el-input v-model="advancedSettingsForm.segmentIdentifier" placeholder="\n\n" />
                  </div>
                  <div class="segment-input-item">
                    <label class="input-label">分段最大长度</label>
                    <div class="input-with-suffix">
                      <el-input-number v-model="advancedSettingsForm.maxSegmentLength" :min="100" :max="4000" :controls="true" controls-position="right" />
                      <span class="input-suffix">tokens</span>
                    </div>
                  </div>
                  <div class="segment-input-item">
                    <label class="input-label">
                      分段重叠长度 
                      <el-tooltip placement="top">
                        <template #content>
                          <div style="max-width: 250px;">设置分段之间的重叠长度可以保留分段之间的语义关系，提升召回效果。建议设置为最大分段长度的10%-25%</div>
                        </template>
                        <el-icon class="help-icon"><QuestionFilled /></el-icon>
                      </el-tooltip>
                    </label>
                    <div class="input-with-suffix">
                      <el-input-number v-model="advancedSettingsForm.overlapLength" :min="0" :max="500" :controls="true" controls-position="right" />
                      <span class="input-suffix">tokens</span>
                    </div>
                  </div>
                </div>

                <!-- 文本预处理规则 -->
                <div class="preprocess-section">
                  <div class="preprocess-title">文本预处理规则</div>
                  <div class="preprocess-checkboxes">
                    <el-checkbox v-model="advancedSettingsForm.removeExtraSpaces">
                      替换掉连续的空格、换行符和制表符
                    </el-checkbox>
                    <el-checkbox v-model="advancedSettingsForm.removeUrls">
                      删除所有 URL 和电子邮件地址
                    </el-checkbox>
                  </div>
                </div>

                <!-- Q&A 分段选项 -->
                <div class="qa-segment-option">
                  <el-checkbox v-model="advancedSettingsForm.useQaSegment">
                    使用 Q&A 分段，语言
                  </el-checkbox>
                  <el-select v-model="advancedSettingsForm.qaLanguage" size="small" style="width: 100px; margin-left: 8px;" :disabled="!advancedSettingsForm.useQaSegment">
                    <el-option label="Chinese" value="Chinese" />
                    <el-option label="English" value="English" />
                  </el-select>
                  <el-tooltip content="开启后将会消耗额外的 token" placement="top">
                    <el-icon class="help-icon"><QuestionFilled /></el-icon>
                  </el-tooltip>
                </div>

                <!-- 底部按钮 -->
                <div class="segment-actions">
                  <el-button @click.stop="previewSegments" :loading="previewLoading">
                    <el-icon><Search /></el-icon>
                    预览块
                  </el-button>
                  <el-button text @click.stop="resetSegmentSettings">重置</el-button>
                </div>
              </div>
            </div>

            <!-- 父子分段模式 - 折叠状态只显示标题 -->
            <div 
              class="mode-container parent-child-mode" 
              :class="{ active: advancedSettingsForm.segmentMode === 'parent-child' }"
              @click="advancedSettingsForm.segmentMode = 'parent-child'"
            >
              <div class="mode-header">
                <div class="mode-icon orange">
                  <el-icon><Connection /></el-icon>
                </div>
                <div class="mode-info">
                  <span class="mode-name">父子分段</span>
                  <span class="mode-desc-text">使用父子模式时，子块用于检索，父块用作上下文</span>
                </div>
              </div>

              <!-- 父子分段模式设置 - 展开时显示 -->
              <div v-if="advancedSettingsForm.segmentMode === 'parent-child'" class="mode-content" @click.stop>
                <!-- 父块设置 -->
                <div class="parent-child-section">
                  <div class="section-header">
                    <span class="section-title">父块用作上下文</span>
                  </div>
                  <div class="parent-type-options">
                    <div 
                      class="type-option" 
                      :class="{ active: advancedSettingsForm.parentChunkType === 'paragraph' }"
                      @click="advancedSettingsForm.parentChunkType = 'paragraph'"
                    >
                      <el-radio v-model="advancedSettingsForm.parentChunkType" label="paragraph">段落</el-radio>
                    </div>
                    <div 
                      class="type-option" 
                      :class="{ active: advancedSettingsForm.parentChunkType === 'fulltext' }"
                      @click="advancedSettingsForm.parentChunkType = 'fulltext'"
                    >
                      <el-radio v-model="advancedSettingsForm.parentChunkType" label="fulltext">全文</el-radio>
                    </div>
                  </div>
                  
                  <!-- 段落模式设置 -->
                  <div v-if="advancedSettingsForm.parentChunkType === 'paragraph'" class="segment-inputs-row two-cols">
                    <div class="segment-input-item">
                      <label class="input-label">
                        分段标识符 
                        <el-tooltip content="用于分割父块的标识符" placement="top">
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </label>
                      <el-input v-model="advancedSettingsForm.parentSegmentIdentifier" placeholder="\n\n" />
                    </div>
                    <div class="segment-input-item">
                      <label class="input-label">分段最大长度</label>
                      <div class="input-with-suffix">
                        <el-input-number v-model="advancedSettingsForm.parentMaxLength" :min="100" :max="10000" :controls="true" controls-position="right" />
                        <span class="input-suffix">tokens</span>
                      </div>
                    </div>
                  </div>
                  
                  <!-- 全文模式警告 -->
                  <div v-if="advancedSettingsForm.parentChunkType === 'fulltext'" class="fulltext-warning">
                    <el-icon class="warning-icon"><Warning /></el-icon>
                    <span>全文模式将整个文档作为父块，建议文档长度不超过 10000 tokens</span>
                  </div>
                </div>

                <!-- 子块设置 -->
                <div class="parent-child-section">
                  <div class="section-header">
                    <span class="section-title">子块用于检索</span>
                  </div>
                  <div class="segment-inputs-row two-cols">
                    <div class="segment-input-item">
                      <label class="input-label">
                        分段标识符 
                        <el-tooltip content="用于分割子块的标识符" placement="top">
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </label>
                      <el-input v-model="advancedSettingsForm.childSegmentIdentifier" placeholder="\n" />
                    </div>
                    <div class="segment-input-item">
                      <label class="input-label">分段最大长度</label>
                      <div class="input-with-suffix">
                        <el-input-number v-model="advancedSettingsForm.childMaxLength" :min="50" :max="2000" :controls="true" controls-position="right" />
                        <span class="input-suffix">tokens</span>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 文本预处理规则 -->
                <div class="preprocess-section">
                  <div class="preprocess-title">文本预处理规则</div>
                  <div class="preprocess-checkboxes">
                    <el-checkbox v-model="advancedSettingsForm.removeExtraSpaces">
                      替换掉连续的空格、换行符和制表符
                    </el-checkbox>
                    <el-checkbox v-model="advancedSettingsForm.removeUrls">
                      删除所有 URL 和电子邮件地址
                    </el-checkbox>
                  </div>
                </div>

                <!-- Q&A 分段选项 -->
                <div class="qa-segment-option">
                  <el-checkbox v-model="advancedSettingsForm.useQaSegment">
                    使用 Q&A 分段，语言
                  </el-checkbox>
                  <el-select v-model="advancedSettingsForm.qaLanguage" size="small" style="width: 100px; margin-left: 8px;" :disabled="!advancedSettingsForm.useQaSegment">
                    <el-option label="Chinese" value="Chinese" />
                    <el-option label="English" value="English" />
                  </el-select>
                  <el-tooltip content="开启后将会消耗额外的 token" placement="top">
                    <el-icon class="help-icon"><QuestionFilled /></el-icon>
                  </el-tooltip>
                </div>

                <!-- 底部按钮 -->
                <div class="segment-actions">
                  <el-button @click.stop="previewSegments" :loading="previewLoading">
                    <el-icon><Search /></el-icon>
                    预览块
                  </el-button>
                  <el-button text @click.stop="resetSegmentSettings">重置</el-button>
                </div>
              </div>
            </div>
            </div>
          </el-collapse-transition>
        </div>

        <!-- 2. 索引方式 -->
        <div class="settings-block collapsible-block">
          <div class="block-title-row clickable" @click="toggleDialogSection('indexMode')">
            <span class="block-title">索引方式</span>
            <el-icon class="collapse-icon" :class="{ expanded: dialogExpandedSections.indexMode }">
              <ArrowDown />
            </el-icon>
          </div>
          <el-collapse-transition>
            <div v-show="dialogExpandedSections.indexMode" class="collapsible-content">
            <!-- 索引方式卡片 -->
            <div class="index-mode-cards">
              <!-- 高质量模式 -->
              <div 
                class="mode-card quality-card" 
                :class="{ active: advancedSettingsForm.indexMode === 'quality' }"
                @click="advancedSettingsForm.indexMode = 'quality'"
              >
                <div class="card-header">
                  <div class="card-icon orange">
                    <el-icon><CirclePlus /></el-icon>
                  </div>
                  <div class="card-title-section">
                    <span class="card-title">高质量</span>
                    <el-tag type="primary" size="small">推荐</el-tag>
                  </div>
                </div>
                <div class="card-desc">
                  调用嵌入模型处理文档以实现更精确的检索，可以帮助LLM生成高质量的答案。
                </div>
              </div>

              <!-- 经济模式 -->
              <div 
                class="mode-card economy-card" 
                :class="{ active: advancedSettingsForm.indexMode === 'economy' }"
                @click="advancedSettingsForm.indexMode = 'economy'"
              >
                <div class="card-header">
                  <div class="card-icon blue">
                    <el-icon><Coin /></el-icon>
                  </div>
                  <div class="card-title-section">
                    <span class="card-title">经济</span>
                  </div>
                </div>
                <div class="card-desc">
                  每个数据块使用10个关键词进行检索，不会消耗任何tokens，但会以降低检索准确性为代价。
                </div>
              </div>
            </div>
            
            <!-- 高质量模式提示 -->
            <div v-if="advancedSettingsForm.indexMode === 'quality'" class="index-mode-notice">
              <el-icon class="notice-icon"><Warning /></el-icon>
              <span>使用高质量模式进行处理入后，无法切换回经济模式。</span>
            </div>
            </div>
          </el-collapse-transition>
        </div>

        <!-- 3. Embedding 模型 -->
        <div class="settings-block collapsible-block">
          <div class="block-title-row clickable" @click="toggleDialogSection('embedding')">
            <span class="block-title">Embedding 模型</span>
            <el-icon class="collapse-icon" :class="{ expanded: dialogExpandedSections.embedding }">
              <ArrowDown />
            </el-icon>
          </div>
          <el-collapse-transition>
            <div v-show="dialogExpandedSections.embedding" class="collapsible-content">
              <el-select v-model="advancedSettingsForm.embeddingModel" style="width: 100%" size="default">
                <el-option :label="systemEmbeddingModel" :value="systemEmbeddingModel" />
              </el-select>
            </div>
          </el-collapse-transition>
        </div>

        <!-- 4. 检索设置 -->
        <div class="settings-block collapsible-block">
          <div class="block-title-row clickable" @click="toggleDialogSection('retrieval')">
            <span class="block-title">检索设置</span>
            <el-icon class="collapse-icon" :class="{ expanded: dialogExpandedSections.retrieval }">
              <ArrowDown />
            </el-icon>
          </div>
          <el-collapse-transition>
            <div v-show="dialogExpandedSections.retrieval" class="collapsible-content retrieval-settings-content">
            <div class="retrieval-header-row">
              <span class="retrieval-header-title">检索设置</span>
              <el-link type="primary" :underline="false" style="font-size: 12px;">了解更多关于检索方法。</el-link>
            </div>
            
            <!-- 向量检索 -->
            <div 
              class="retrieval-option-card" 
              :class="{ active: advancedSettingsForm.retrievalMode === 'vector' }"
              @click="advancedSettingsForm.retrievalMode = 'vector'"
            >
              <div class="option-header">
                <div class="option-icon purple">
                  <el-icon><Grid /></el-icon>
                </div>
                <span class="option-title">向量检索</span>
              </div>
              <div class="option-desc">通过生成查询嵌入并查询与其向量表示最相似的文本分段</div>
              
              <!-- 向量检索详细设置 - 只在向量检索模式下显示 -->
              <template v-if="advancedSettingsForm.retrievalMode === 'vector'">
                <div class="option-detail" @click.stop>
                  <div class="rerank-row">
                    <el-switch v-model="advancedSettingsForm.enableRerank" />
                    <span class="rerank-label">Rerank 模型</span>
                    <el-tooltip placement="top">
                      <template #content>
                        <div style="max-width: 250px;">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序</div>
                      </template>
                      <el-icon class="help-icon"><QuestionFilled /></el-icon>
                    </el-tooltip>
                  </div>
                  
                  <div v-if="advancedSettingsForm.enableRerank" class="rerank-model-row">
                    <el-select v-model="advancedSettingsForm.rerankModel" style="width: 100%" size="small">
                      <template #prefix>
                        <el-icon style="color: #409eff;"><Connection /></el-icon>
                      </template>
                      <el-option :label="systemRerankModel" :value="systemRerankModel" />
                    </el-select>
                  </div>
                  
                  <div class="params-row">
                    <div class="param-item">
                      <label class="param-label">
                        Top K
                        <el-tooltip placement="top">
                          <template #content>
                            <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                          </template>
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </label>
                      <div class="param-input-row">
                        <el-input-number v-model="advancedSettingsForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                        <el-slider v-model="advancedSettingsForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                      </div>
                    </div>
                    <div class="param-item">
                      <div class="param-label-row">
                        <el-checkbox v-model="advancedSettingsForm.enableScoreThreshold" size="small" />
                        <label class="param-label">
                          Score 阈值
                          <el-tooltip placement="top">
                            <template #content>
                              <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                            </template>
                            <el-icon class="help-icon"><QuestionFilled /></el-icon>
                          </el-tooltip>
                        </label>
                      </div>
                      <div class="param-input-row">
                        <el-input-number 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" :precision="1" 
                          size="small" style="width: 90px"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                          :controls="true"
                        />
                        <el-slider 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" 
                          style="flex: 1; margin-left: 12px;"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </template>
            </div>
            
            <!-- 全文检索 -->
            <div 
              class="retrieval-option-card" 
              :class="{ active: advancedSettingsForm.retrievalMode === 'fulltext' }"
              @click="advancedSettingsForm.retrievalMode = 'fulltext'"
            >
              <div class="option-header">
                <div class="option-icon blue">
                  <el-icon><Document /></el-icon>
                </div>
                <span class="option-title">全文检索</span>
              </div>
              <div class="option-desc">索引文档中的所有词汇，从而允许用户查询任意词汇，并返回包含这些词汇的文本片段</div>
              
              <!-- 全文检索详细设置 - 只在全文检索模式下显示 -->
              <template v-if="advancedSettingsForm.retrievalMode === 'fulltext'">
                <div class="option-detail" @click.stop>
                  <div class="rerank-row">
                    <el-switch v-model="advancedSettingsForm.enableRerank" />
                    <span class="rerank-label">Rerank 模型</span>
                    <el-tooltip placement="top">
                      <template #content>
                        <div style="max-width: 250px;">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序</div>
                      </template>
                      <el-icon class="help-icon"><QuestionFilled /></el-icon>
                    </el-tooltip>
                  </div>
                  
                  <div v-if="advancedSettingsForm.enableRerank" class="rerank-model-row">
                    <el-select v-model="advancedSettingsForm.rerankModel" style="width: 100%" size="small">
                      <template #prefix>
                        <el-icon style="color: #409eff;"><Connection /></el-icon>
                      </template>
                      <el-option :label="systemRerankModel" :value="systemRerankModel" />
                    </el-select>
                  </div>
                  
                  <div class="params-row">
                    <div class="param-item">
                      <label class="param-label">
                        Top K
                        <el-tooltip placement="top">
                          <template #content>
                            <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                          </template>
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </label>
                      <div class="param-input-row">
                        <el-input-number v-model="advancedSettingsForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                        <el-slider v-model="advancedSettingsForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                      </div>
                    </div>
                    <div class="param-item">
                      <div class="param-label-row">
                        <el-checkbox v-model="advancedSettingsForm.enableScoreThreshold" size="small" />
                        <label class="param-label">
                          Score 阈值
                          <el-tooltip placement="top">
                            <template #content>
                              <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                            </template>
                            <el-icon class="help-icon"><QuestionFilled /></el-icon>
                          </el-tooltip>
                        </label>
                      </div>
                      <div class="param-input-row">
                        <el-input-number 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" :precision="1" 
                          size="small" style="width: 90px"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                          :controls="true"
                        />
                        <el-slider 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" 
                          style="flex: 1; margin-left: 12px;"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </template>
            </div>
            
            <!-- 混合检索 -->
            <div 
              class="retrieval-option-card" 
              :class="{ active: advancedSettingsForm.retrievalMode === 'hybrid' }"
              @click="advancedSettingsForm.retrievalMode = 'hybrid'"
            >
              <div class="option-header">
                <div class="option-icon green">
                  <el-icon><Connection /></el-icon>
                </div>
                <span class="option-title">混合检索</span>
                <el-tag size="small" type="primary" class="recommend-tag">推荐</el-tag>
              </div>
              <div class="option-desc">同时执行全文检索和向量检索，并应用重排序步骤，从两类查询结果中选择匹配用户问题的最佳结果。</div>
              
              <!-- 混合检索详细设置 - 只在混合检索模式下显示 -->
              <template v-if="advancedSettingsForm.retrievalMode === 'hybrid'">
                <div class="option-detail" @click.stop>
                  <!-- 权重设置 vs Rerank 模型选择 -->
                  <div class="hybrid-mode-selector">
                    <div 
                      class="hybrid-mode-card" 
                      :class="{ active: advancedSettingsForm.hybridMode === 'weight' }"
                      @click="advancedSettingsForm.hybridMode = 'weight'"
                    >
                      <div class="hybrid-mode-icon blue">
                        <el-icon><Setting /></el-icon>
                      </div>
                      <div class="hybrid-mode-content">
                        <div class="hybrid-mode-title">权重设置</div>
                        <div class="hybrid-mode-desc">通过调整分配的权重，重新排序策略确定是优先进行语义匹配还是关键字匹配。</div>
                      </div>
                      <el-radio v-model="advancedSettingsForm.hybridMode" label="weight" class="hybrid-mode-radio" />
                    </div>
                    <div 
                      class="hybrid-mode-card" 
                      :class="{ active: advancedSettingsForm.hybridMode === 'rerank' }"
                      @click="advancedSettingsForm.hybridMode = 'rerank'"
                    >
                      <div class="hybrid-mode-icon purple">
                        <el-icon><Grid /></el-icon>
                      </div>
                      <div class="hybrid-mode-content">
                        <div class="hybrid-mode-title">Rerank 模型</div>
                        <div class="hybrid-mode-desc">重排序模型将根据候选文档列表与用户问题语义匹配度进行重新排序，从而改进语义排序的结果</div>
                      </div>
                      <el-radio v-model="advancedSettingsForm.hybridMode" label="rerank" class="hybrid-mode-radio" />
                    </div>
                  </div>
                  
                  <!-- Rerank 模型选择器 (仅在选择 rerank 模式时显示) -->
                  <div v-if="advancedSettingsForm.hybridMode === 'rerank'" class="rerank-model-row">
                    <el-select v-model="advancedSettingsForm.rerankModel" style="width: 100%" size="small">
                      <template #prefix>
                        <el-icon style="color: #409eff;"><Connection /></el-icon>
                      </template>
                      <el-option :label="systemRerankModel" :value="systemRerankModel" />
                    </el-select>
                  </div>
                  
                  <!-- 权重滑块 (仅在选择 weight 模式时显示) -->
                  <div v-if="advancedSettingsForm.hybridMode === 'weight'" class="weight-slider-section">
                    <el-slider 
                      v-model="advancedSettingsForm.semanticWeight" 
                      :min="0" :max="1" :step="0.1"
                      :format-tooltip="(val: number) => `语义: ${val.toFixed(1)}`"
                    />
                    <div class="weight-labels">
                      <span class="weight-label semantic">语义 {{ advancedSettingsForm.semanticWeight.toFixed(1) }}</span>
                      <span class="weight-label keyword">{{ (1 - advancedSettingsForm.semanticWeight).toFixed(1) }} 关键词</span>
                    </div>
                  </div>
                  
                  <div class="params-row">
                    <div class="param-item">
                      <label class="param-label">
                        Top K
                        <el-tooltip placement="top">
                          <template #content>
                            <div style="max-width: 250px;">用于筛选与用户问题相似度最高的文本片段</div>
                          </template>
                          <el-icon class="help-icon"><QuestionFilled /></el-icon>
                        </el-tooltip>
                      </label>
                      <div class="param-input-row">
                        <el-input-number v-model="advancedSettingsForm.topK" :min="1" :max="20" size="small" style="width: 70px" />
                        <el-slider v-model="advancedSettingsForm.topK" :min="1" :max="20" style="flex: 1; margin-left: 12px;" />
                      </div>
                    </div>
                    <div class="param-item">
                      <div class="param-label-row">
                        <el-checkbox v-model="advancedSettingsForm.enableScoreThreshold" size="small" />
                        <label class="param-label">
                          Score 阈值
                          <el-tooltip placement="top">
                            <template #content>
                              <div style="max-width: 250px;">用于设置文本片段筛选的相似度阈值</div>
                            </template>
                            <el-icon class="help-icon"><QuestionFilled /></el-icon>
                          </el-tooltip>
                        </label>
                      </div>
                      <div class="param-input-row">
                        <el-input-number 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" :precision="1" 
                          size="small" style="width: 90px"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                          :controls="true"
                        />
                        <el-slider 
                          v-model="advancedSettingsForm.scoreThreshold" 
                          :min="0" :max="1" :step="0.1" 
                          style="flex: 1; margin-left: 12px;"
                          :disabled="!advancedSettingsForm.enableScoreThreshold"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </template>
            </div>
            </div>
          </el-collapse-transition>
        </div>

      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="advancedSettingsDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveAdvancedSettings" :loading="savingAdvancedSettings">
            保存更改
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 元数据管理对话框 -->
    <el-dialog 
      v-model="metadataDialogVisible" 
      title="元数据" 
      width="480px"
      class="metadata-dialog"
    >
      <div class="metadata-dialog-content">
        <p class="metadata-desc">
          元数据是关于文档的数据，用于描述文档的属性。元数据可以帮助您更好地组织和管理文档。
        </p>
        
        <el-button type="primary" class="add-metadata-btn" @click="addCustomMetadata">
          <el-icon><Plus /></el-icon>
          添加元数据
        </el-button>
        
        <div class="built-in-toggle">
          <el-switch v-model="showBuiltInMetadata" />
          <span class="toggle-label">内置</span>
          <el-tooltip content="启用或禁用内置元数据字段" placement="top">
            <el-icon class="help-icon"><QuestionFilled /></el-icon>
          </el-tooltip>
        </div>
        
        <div class="metadata-fields-list">
          <div 
            v-for="field in builtInMetadataFields" 
            :key="field.id"
            class="metadata-field-item"
            :class="{ 'field-disabled': !showBuiltInMetadata }"
          >
            <div class="field-info">
              <el-icon class="field-type-icon">
                <Timer v-if="field.type === 'time'" />
                <Document v-else />
              </el-icon>
              <span class="field-name">{{ field.name }}</span>
              <span class="field-type">{{ field.type }}</span>
            </div>
            <span class="field-status" :class="{ disabled: !showBuiltInMetadata }">
              {{ showBuiltInMetadata ? '已启用' : '已禁用' }}
            </span>
          </div>
        </div>
        
        <div v-if="customMetadataFields.length > 0" class="metadata-fields-list custom-fields">
          <div 
            v-for="field in customMetadataFields" 
            :key="field.id"
            class="metadata-field-item"
          >
            <div class="field-info">
              <el-icon class="field-type-icon">
                <Timer v-if="field.type === 'time'" />
                <Document v-else />
              </el-icon>
              <span class="field-name">{{ field.name }}</span>
              <span class="field-type">{{ field.type }}</span>
            </div>
            <div class="field-actions">
              <el-button text size="small" class="field-action-btn" @click="editMetadataField(field)">
                <el-icon><Edit /></el-icon>
              </el-button>
              <el-button text size="small" class="field-action-btn delete-btn" @click="deleteMetadataField(field)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 新建元数据对话框 -->
    <el-dialog 
      v-model="addMetadataDialogVisible" 
      width="400px"
      class="add-metadata-dialog"
      :show-close="false"
    >
      <template #header>
        <div class="add-metadata-header">
          <el-link type="primary" @click="backToMetadataList" class="back-link">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </el-link>
          <span class="dialog-title">新建元数据</span>
        </div>
      </template>
      
      <div class="add-metadata-content">
        <div class="form-item">
          <label class="form-label">类型</label>
          <div class="type-selector">
            <div 
              class="type-option" 
              :class="{ active: newMetadataForm.type === 'string' }"
              @click="newMetadataForm.type = 'string'"
            >
              String
            </div>
            <div 
              class="type-option" 
              :class="{ active: newMetadataForm.type === 'number' }"
              @click="newMetadataForm.type = 'number'"
            >
              Number
            </div>
            <div 
              class="type-option" 
              :class="{ active: newMetadataForm.type === 'time' }"
              @click="newMetadataForm.type = 'time'"
            >
              Time
            </div>
          </div>
        </div>
        
        <div class="form-item">
          <label class="form-label">名称</label>
          <el-input 
            v-model="newMetadataForm.name" 
            placeholder="添加元数据名称"
            @keyup.enter="saveNewMetadata"
          />
        </div>
      </div>
      
      <template #footer>
        <div class="add-metadata-footer">
          <el-button @click="backToMetadataList">取消</el-button>
          <el-button type="primary" @click="saveNewMetadata">保存</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 编辑元数据对话框 -->
    <el-dialog 
      v-model="editMetadataDialogVisible" 
      width="400px"
      class="add-metadata-dialog"
      :show-close="false"
    >
      <template #header>
        <div class="add-metadata-header">
          <a class="back-link" href="javascript:;" @click="cancelEditMetadata">
            <el-icon><ArrowLeft /></el-icon>
            返回
          </a>
          <span class="dialog-title">编辑元数据</span>
        </div>
      </template>
      
      <div class="add-metadata-content">
        <div class="form-item">
          <label class="form-label">类型</label>
          <div class="type-selector">
            <div 
              class="type-option" 
              :class="{ active: editMetadataForm.type === 'string' }"
              @click="editMetadataForm.type = 'string'"
            >
              String
            </div>
            <div 
              class="type-option" 
              :class="{ active: editMetadataForm.type === 'number' }"
              @click="editMetadataForm.type = 'number'"
            >
              Number
            </div>
            <div 
              class="type-option" 
              :class="{ active: editMetadataForm.type === 'time' }"
              @click="editMetadataForm.type = 'time'"
            >
              Time
            </div>
          </div>
        </div>
        
        <div class="form-item">
          <label class="form-label">名称</label>
          <el-input 
            v-model="editMetadataForm.name" 
            placeholder="编辑元数据名称"
            @keyup.enter="saveEditMetadata"
          />
        </div>
      </div>
      
      <template #footer>
        <div class="add-metadata-footer">
          <el-button @click="cancelEditMetadata">取消</el-button>
          <el-button type="primary" @click="saveEditMetadata">保存</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 添加文件对话框 -->
    <el-dialog 
      v-model="addFileDialogVisible" 
      title="添加文件到知识库" 
      width="600px"
      :close-on-click-modal="false"
    >
      <h3 class="wizard-section-title">上传文本文件</h3>
      <div class="upload-area">
        <el-upload
          drag
          multiple
          :auto-upload="false"
          :on-change="(file: any, fileList: any[]) => handleAddFileExceed(fileList.map((f: any) => f.raw))"
          :on-remove="(file: any, fileList: any[]) => handleAddFileExceed(fileList.map((f: any) => f.raw))"
          :file-list="addFileUploadList"
          action="#" 
        >
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">
            拖拽文件至此，或者 <em>选择文件</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              已支持 TXT、MARKDOWN、MDX、PDF、HTML、XLSX、XLS、DOCX、CSV、MD、HTM，每个文件不超过 15MB。
            </div>
          </template>
        </el-upload>
      </div>
      
      <div v-if="addFileUploading" class="upload-progress">
        <div class="progress-status">{{ addFileStatusMessage }}</div>
        <el-progress :percentage="addFileProgress" :status="addFileProgress === 100 ? 'success' : ''" />
      </div>

      <template #footer>
        <el-button @click="addFileDialogVisible = false">取消</el-button>
        <el-button 
          type="primary" 
          :loading="addFileUploading" 
          :disabled="addFileUploadList.length === 0"
          @click="submitAddFile"
        >
          开始上传
        </el-button>
      </template>
    </el-dialog>

    <!-- 创建空知识库对话框 -->
    <el-dialog v-model="emptyKbDialogVisible" title="创建空知识库" width="450px">
      <p style="color: #5f6368; margin-bottom: 20px; font-size: 14px;">
        创建空知识库后不包含任何文档，您可以在后续上传文档到知识库中。
      </p>
      <el-form :model="emptyKbForm" label-position="top">
        <el-form-item label="知识库名称" required>
          <el-input 
            v-model="emptyKbForm.name" 
            placeholder="请输入知识库名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="emptyKbDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmCreateEmptyKb" :disabled="!emptyKbForm.name.trim()">确定</el-button>
      </template>
    </el-dialog>

    <!-- 批量索引对话框 -->
    <el-dialog v-model="indexDialogVisible" title="批量索引" width="500px">
      <el-form :model="indexForm" label-width="100px">
        <el-form-item label="处理数量">
          <el-input-number v-model="indexForm.limit" :min="1" :max="1000" style="width: 100%" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="indexDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="indexing" @click="confirmBatchIndex">开始索引</el-button>
      </template>
    </el-dialog>

    <!-- 文档预览对话框 -->
    <el-dialog v-model="previewDialogVisible" :title="previewDoc?.title || '文档预览'" width="80%" top="5vh">
      <div v-if="previewDoc" class="preview-content">
        <div class="doc-info">
          <div class="info-item"><span class="label">来源链接：</span><el-link :href="previewDoc.source_url" target="_blank" type="primary">{{ previewDoc.source_url }}</el-link></div>
          <div class="info-item"><span class="label">入库时间：</span><span>{{ formatDateTime(previewDoc.crawl_date) }}</span></div>
        </div>
        <el-divider />
        <div class="doc-content">
          <h3>文档内容</h3>
          <div v-if="loadingContent" class="loading-content"><el-icon class="is-loading"><Loading /></el-icon><span>加载中...</span></div>
          <div v-else-if="previewContent" class="markdown-body" v-html="renderMarkdown(previewContent)"></div>
          <el-empty v-else description="暂无内容" />
        </div>
        <!-- 图片区域 -->
        <div v-if="previewImages.length > 0" class="images-section">
          <el-divider />
          <h3>图片 ({{ previewImages.length }})</h3>
          <div class="images-grid">
            <el-image 
              v-for="(img, index) in previewImages" 
              :key="index"
              :src="img"
              :preview-src-list="previewImages"
              :initial-index="index"
              fit="cover"
              class="preview-image"
              lazy
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                  <span>加载失败</span>
                </div>
              </template>
            </el-image>
          </div>
        </div>
        <!-- 外部链接区域 -->
        <div v-if="previewExternalLinks.length > 0" class="external-links-section">
          <el-divider />
          <h3>页面中发现的链接 ({{ previewExternalLinks.length }})</h3>
          <div class="external-links-list">
            <div v-for="(link, index) in previewExternalLinks" :key="index" class="external-link-item">
              <el-icon><Link /></el-icon>
              <el-link :href="link" target="_blank" type="primary" class="link-url">{{ link }}</el-link>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="previewDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 知识库设置对话框 -->
    <el-dialog v-model="kbSettingsDialogVisible" title="知识库设置" width="450px">
      <el-form :model="kbSettingsForm" label-position="top">
        <el-form-item label="知识库名称" required>
          <el-input 
            v-model="kbSettingsForm.name" 
            placeholder="请输入知识库名称"
            maxlength="50"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="kbSettingsForm.description" 
            type="textarea"
            :rows="3"
            placeholder="请输入知识库描述"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="kbSettingsDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveKbSettings" :loading="savingKbSettings">保存</el-button>
      </template>
    </el-dialog>

    <!-- 管理标签对话框 -->
    <el-dialog v-model="manageTagsDialogVisible" title="管理标签" width="450px" close-on-click-modal close-on-press-escape @close="manageTagsDialogVisible = false">
      <div class="manage-tags-content" @click.stop>
        <div class="create-tag-row">
          <el-input 
            v-model="newTagName" 
            placeholder="创建新标签"
            maxlength="20"
            show-word-limit
            @keyup.enter="createNewTag"
          />
          <el-button type="primary" @click="createNewTag" :disabled="!newTagName.trim()">创建</el-button>
        </div>
        <div class="tags-list">
          <div v-if="allTags.length === 0" class="empty-tags">
            <el-icon><CollectionTag /></el-icon>
            <span>暂无标签，请创建</span>
          </div>
          <div v-else v-for="tag in allTags" :key="tag.id" class="tag-row">
            <div class="tag-info">
              <el-icon><CollectionTag /></el-icon>
              <span class="tag-name">{{ tag.name }}</span>
            </div>
            <el-button text type="danger" size="small" class="delete-btn" @click="deleteTag(tag.id)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="manageTagsDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import MarkdownIt from 'markdown-it'
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Folder, ArrowLeft, ArrowRight, ArrowDown, Refresh, Upload, Search, View, Loading, Document, Link, Notebook, Connection, UploadFilled, Delete, CircleCheck, Star, Coin, Setting, QuestionFilled, Warning, WarningFilled, CirclePlus, Grid, MoreFilled, CollectionTag, Close, DocumentCopy, VideoPlay, Edit, Clock, Aim, Timer, CircleClose } from '@element-plus/icons-vue'
import { getDocuments, batchIndex, DocumentListItem } from '@/api/query'
import { getKnowledgeBases, createKnowledgeBase, uploadDocumentToKb, downloadDocument, updateKnowledgeBase, deleteKnowledgeBase, KnowledgeBase, startVectorize, getVectorizeStatus, reorderKnowledgeBases, updateDocument, getRecallHistory, RecallHistoryItem, deleteDocumentFromKb } from '@/api/knowledgeBase'
import draggable from 'vuedraggable'
import { getVectorSettings } from '@/api/settings'

const router = useRouter()
const route = useRoute()

// Markdown rendering
// @ts-ignore
const md = new MarkdownIt({ html: true, linkify: true, breaks: true })
const renderMarkdown = (content: string) => {
  return md.render(content || '')
}

// 系统设置的 Embedding 模型
const systemEmbeddingModel = ref('bge-large-zh-v1.5')
const systemRerankModel = ref('bge-reranker-v2-m3')

// 加载系统设置
const loadSystemSettings = async () => {
  try {
    const vectorSettings = await getVectorSettings()
    if (vectorSettings.embedding_model) {
      systemEmbeddingModel.value = vectorSettings.embedding_model
    }
    if (vectorSettings.rerank_model) {
      systemRerankModel.value = vectorSettings.rerank_model
    }
  } catch (error) {
    console.error('加载系统设置失败:', error)
  }
}

const knowledgeBases = ref<KnowledgeBase[]>([])
const loadingKbs = ref(false)

// 知识库列表分页
const kbCurrentPage = ref(1)
const kbPageSize = ref(12)
const kbPageSizes = [6, 12, 24, 48]

// 计算当前页显示的知识库
const paginatedKnowledgeBases = computed(() => {
  const start = (kbCurrentPage.value - 1) * kbPageSize.value
  const end = start + kbPageSize.value
  return knowledgeBases.value.slice(start, end)
})

// 知识库总数
const kbTotal = computed(() => knowledgeBases.value.length)

// 知识库分页变化处理
const handleKbPageChange = (page: number) => {
  kbCurrentPage.value = page
}

const handleKbSizeChange = (size: number) => {
  kbPageSize.value = size
  kbCurrentPage.value = 1 // 重置到第一页
}

// 判断知识库是否在当前页
const isKbInCurrentPage = (index: number) => {
  const start = (kbCurrentPage.value - 1) * kbPageSize.value
  const end = start + kbPageSize.value
  return index >= start && index < end
}

// 知识库向量化状态
const kbVectorizeStatus = ref<Record<string, {
  status: string
  total: number
  processed: number
  failed: number
  message: string
}>>({})
let vectorizeStatusPollingTimer: ReturnType<typeof setInterval> | null = null

// 获取向量化状态样式类
const getVectorizeStatusClass = (kb: KnowledgeBase) => {
  const status = kbVectorizeStatus.value[kb.id]
  if (status?.status === 'processing') return 'processing'
  if (kb.vectorCount > 0 && kb.vectorCount >= kb.documentCount) return 'success'
  if (kb.vectorCount > 0 && kb.vectorCount < kb.documentCount) return 'warning'
  return 'pending'
}

// 轮询所有知识库的向量化状态
const pollVectorizeStatus = async () => {
  for (const kb of knowledgeBases.value) {
    try {
      const status = await getVectorizeStatus(kb.id)
      if (status.status === 'processing' || status.status === 'waiting') {
        kbVectorizeStatus.value[kb.id] = {
          status: status.status,
          total: status.total || 0,
          processed: status.processed || 0,
          failed: status.failed || 0,
          message: status.message || ''
        }
      } else {
        // 如果不是处理中状态，清除该知识库的状态
        delete kbVectorizeStatus.value[kb.id]
      }
    } catch (error) {
      // 忽略错误，继续轮询其他知识库
    }
  }
}

// 启动向量化状态轮询
const startVectorizeStatusPolling = () => {
  stopVectorizeStatusPolling()
  // 立即执行一次
  pollVectorizeStatus()
  // 每5秒轮询一次
  vectorizeStatusPollingTimer = setInterval(pollVectorizeStatus, 5000)
}

// 停止向量化状态轮询
const stopVectorizeStatusPolling = () => {
  if (vectorizeStatusPollingTimer) {
    clearInterval(vectorizeStatusPollingTimer)
    vectorizeStatusPollingTimer = null
  }
}

// 加载知识库列表
const loadKnowledgeBases = async () => {
  loadingKbs.value = true
  try {
    const res = await getKnowledgeBases()
    knowledgeBases.value = res.map(kb => ({
      id: kb.id,
      name: kb.name,
      description: kb.description || '',
      color: kb.color,
      documentCount: kb.documentCount,
      vectorCount: kb.vectorCount,
      updatedAt: kb.updatedAt
    }))
    
    // 检查默认知识库是否需要自动向量化
    await autoVectorizeDefaultKbs()
  } catch (error) {
    console.error('加载知识库失败:', error)
    // 如果加载失败，使用默认知识库
    knowledgeBases.value = [
      { id: 'default', name: '默认知识库', description: '系统默认知识库', color: '#4285f4', documentCount: 0, vectorCount: 0, updatedAt: new Date().toISOString() }
    ]
  } finally {
    loadingKbs.value = false
    // 启动向量化状态轮询
    startVectorizeStatusPolling()
  }
}

// 默认知识库ID列表
const DEFAULT_KB_IDS = ['default', 'smart_default']

// 自动向量化默认知识库
const autoVectorizeDefaultKbs = async () => {
  for (const kb of knowledgeBases.value) {
    // 只处理默认知识库
    if (!DEFAULT_KB_IDS.includes(kb.id)) continue
    
    // 检查是否处于待向量化状态（有文档但没有向量）
    const needsVectorize = kb.documentCount > 0 && kb.vectorCount === 0
    
    // 检查是否正在向量化
    const isProcessing = kbVectorizeStatus.value[kb.id]?.status === 'processing'
    
    if (needsVectorize && !isProcessing) {
      console.log(`自动向量化默认知识库: ${kb.name} (${kb.id})`)
      try {
        await startVectorize(kb.id)
        console.log(`已启动向量化: ${kb.name}`)
      } catch (error) {
        console.error(`启动向量化失败: ${kb.name}`, error)
      }
    }
  }
}

// 拖拽排序处理
const onDragEnd = async () => {
  try {
    // 获取新的排序顺序
    const kb_ids = knowledgeBases.value.map(kb => kb.id)
    await reorderKnowledgeBases({ kb_ids })
  } catch (error) {
    console.error('保存排序失败:', error)
    ElMessage.error('保存排序失败')
    // 重新加载以恢复原始顺序
    await loadKnowledgeBases()
  }
}

// 知识库设置对话框
const kbSettingsDialogVisible = ref(false)
const savingKbSettings = ref(false)
const kbSettingsForm = ref({
  id: '',
  name: '',
  description: ''
})

// ============ 新增模块逻辑 ============

// --- 召回测试 ---
const recallTestDialogVisible = ref(false)
const recallLoading = ref(false)
const recallResults = ref<any[]>([])
const recallHistory = ref<RecallHistoryItem[]>([])
const recallForm = ref({
  query: '',
  retrievalMode: 'hybrid', // vector, fulltext, hybrid
  topK: 5,
  scoreThreshold: 0.5,
  enableScoreThreshold: false,
  rerankModel: '',
  enableRerank: true,
  hybridMode: 'rerank',
  semanticWeight: 0.7
})

// --- 召回测试设置 ---
const recallSettingsDialogVisible = ref(false)
const tempRecallForm = ref({ ...recallForm.value })

const openRecallSettings = () => {
  // 深拷贝当前设置到临时表单
  tempRecallForm.value = JSON.parse(JSON.stringify(recallForm.value))
  recallSettingsDialogVisible.value = true
}

const saveRecallSettings = () => {
  // 应用更改
  Object.assign(recallForm.value, tempRecallForm.value)
  recallSettingsDialogVisible.value = false
  ElMessage.success('检索设置已保存')
}

const loadRecallHistory = async () => {
  if (!selectedKnowledgeBase.value) return
  try {
    const res = await getRecallHistory(selectedKnowledgeBase.value.id)
    recallHistory.value = res.items
  } catch (error) {
    console.error('获取召回测试历史失败:', error)
  }
}

const openRecallTest = () => {
  // 初始化默认值
  if (!recallForm.value.rerankModel) {
    recallForm.value.rerankModel = systemRerankModel.value
  }
  recallTestDialogVisible.value = true
  loadRecallHistory()
}

const runRecallTest = async () => {
  if (!selectedKnowledgeBase.value) return
  if (!recallForm.value.query.trim()) {
    ElMessage.warning('请输入测试问题')
    return
  }
  
  recallLoading.value = true
  recallResults.value = []
  
  try {
    // 动态导入API避免循环依赖或未定义
    const { recallTest } = await import('@/api/knowledgeBase')
    const res = await recallTest(selectedKnowledgeBase.value.id, {
      query: recallForm.value.query,
      retrieval_mode: recallForm.value.retrievalMode as any,
      top_k: recallForm.value.topK,
      score_threshold: recallForm.value.scoreThreshold,
      enable_score_threshold: recallForm.value.enableScoreThreshold,
      enable_rerank: recallForm.value.enableRerank,
      rerank_model: recallForm.value.rerankModel,
      hybrid_mode: recallForm.value.hybridMode as any,
      semantic_weight: recallForm.value.semanticWeight
    })
    
    recallResults.value = res.results
    ElMessage.success(`召回测试完成，耗时 ${res.elapsed_ms}ms`)
    // 刷新历史记录
    loadRecallHistory()
  } catch (error: any) {
    console.error('召回测试失败:', error)
    ElMessage.error('召回测试失败: ' + (error.message || '未知错误'))
  } finally {
    recallLoading.value = false
  }
}

// --- 元数据管理 (Metadata) ---
const metadataDialogVisible = ref(false)
const showBuiltInMetadata = ref(true)
const addMetadataDialogVisible = ref(false)

// 元数据字段接口定义
interface MetadataField {
  id: string
  name: string
  type: 'string' | 'number' | 'time'
  builtIn: boolean
  enabled: boolean
}

// 新建元数据表单
const newMetadataForm = ref({
  name: '',
  type: 'string' as 'string' | 'number' | 'time'
})

// 内置元数据字段
const builtInMetadataFields = ref<MetadataField[]>([
  { id: 'document_name', name: 'document_name', type: 'string', builtIn: true, enabled: false },
  { id: 'uploader', name: 'uploader', type: 'string', builtIn: true, enabled: false },
  { id: 'upload_date', name: 'upload_date', type: 'time', builtIn: true, enabled: false },
  { id: 'last_update_date', name: 'last_update_date', type: 'time', builtIn: true, enabled: false },
  { id: 'source', name: 'source', type: 'string', builtIn: true, enabled: false }
])

// 自定义元数据字段
const customMetadataFields = ref<MetadataField[]>([])

// 打开元数据弹窗
const openMetadataDialog = () => {
  metadataDialogVisible.value = true
}

// 打开添加元数据弹窗
const addCustomMetadata = () => {
  newMetadataForm.value = { name: '', type: 'string' }
  addMetadataDialogVisible.value = true
}

// 返回元数据列表
const backToMetadataList = () => {
  addMetadataDialogVisible.value = false
}

// 保存新元数据
const saveNewMetadata = () => {
  const name = newMetadataForm.value.name.trim()
  
  if (!name) {
    ElMessage.warning('请输入元数据名称')
    return
  }
  
  // 验证名称格式：只能包含小写字母、数字和下划线，必须以小写字母开头
  const namePattern = /^[a-z][a-z0-9_]*$/
  if (!namePattern.test(name)) {
    ElMessage.error('元数据名称只能包含小写字母、数字和下划线，并且必须以小写字母开头')
    return
  }
  
  // 检查名称是否已存在
  const allFields = [...builtInMetadataFields.value, ...customMetadataFields.value]
  if (allFields.some(f => f.name === name)) {
    ElMessage.warning('该元数据名称已存在')
    return
  }
  
  // 添加新的自定义元数据
  customMetadataFields.value.push({
    id: `custom_${Date.now()}`,
    name: name,
    type: newMetadataForm.value.type,
    builtIn: false,
    enabled: true
  })
  
  ElMessage.success('元数据添加成功')
  addMetadataDialogVisible.value = false
}

// 切换元数据字段启用状态
const toggleMetadataField = (field: MetadataField) => {
  field.enabled = !field.enabled
}

// 编辑元数据对话框状态
const editMetadataDialogVisible = ref(false)
const editingMetadataField = ref<MetadataField | null>(null)
const editMetadataForm = ref({
  name: '',
  type: 'string' as 'string' | 'number' | 'time'
})

// 打开编辑元数据弹窗
const editMetadataField = (field: MetadataField) => {
  editingMetadataField.value = field
  editMetadataForm.value = {
    name: field.name,
    type: field.type
  }
  editMetadataDialogVisible.value = true
}

// 保存编辑的元数据
const saveEditMetadata = () => {
  if (!editingMetadataField.value) return
  
  const name = editMetadataForm.value.name.trim()
  
  if (!name) {
    ElMessage.warning('请输入元数据名称')
    return
  }
  
  // 验证名称格式
  const namePattern = /^[a-z][a-z0-9_]*$/
  if (!namePattern.test(name)) {
    ElMessage.error('元数据名称只能包含小写字母、数字和下划线，并且必须以小写字母开头')
    return
  }
  
  // 检查名称是否已存在（排除当前编辑的字段）
  const allFields = [...builtInMetadataFields.value, ...customMetadataFields.value]
  if (allFields.some(f => f.name === name && f.id !== editingMetadataField.value?.id)) {
    ElMessage.warning('该元数据名称已存在')
    return
  }
  
  // 更新字段
  editingMetadataField.value.name = name
  editingMetadataField.value.type = editMetadataForm.value.type
  
  ElMessage.success('元数据修改成功')
  editMetadataDialogVisible.value = false
  editingMetadataField.value = null
}

// 取消编辑元数据
const cancelEditMetadata = () => {
  editMetadataDialogVisible.value = false
  editingMetadataField.value = null
}

// 删除元数据字段
const deleteMetadataField = async (field: MetadataField) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除元数据 "${field.name}" 吗？`,
      '删除确认',
      { type: 'warning' }
    )
    const index = customMetadataFields.value.findIndex(f => f.id === field.id)
    if (index !== -1) {
      customMetadataFields.value.splice(index, 1)
      ElMessage.success('元数据删除成功')
    }
  } catch {}
}

// --- 高级设置 (Settings) ---
const advancedSettingsDialogVisible = ref(false)
const savingAdvancedSettings = ref(false)
const dialogExpandedSections = ref({
  segmentSettings: true,
  indexMode: true,
  embedding: true,
  retrieval: true
})

const toggleDialogSection = (section: keyof typeof dialogExpandedSections.value) => {
  dialogExpandedSections.value[section] = !dialogExpandedSections.value[section]
}

const advancedSettingsForm = ref({
  // 分段设置
  segmentMode: 'general',
  segmentIdentifier: '\\n\\n',
  maxSegmentLength: 500,
  overlapLength: 50,
  parentChunkType: 'paragraph',
  parentSegmentIdentifier: '\\n\\n',
  parentMaxLength: 500,
  childSegmentIdentifier: '\\n',
  childMaxLength: 200,
  removeExtraSpaces: true,
  removeUrls: true,
  useQaSegment: false,
  qaLanguage: 'Chinese',
  
  // 索引方式
  indexMode: 'quality',
  embeddingModel: systemEmbeddingModel.value,
  
  // 检索设置
  retrievalMode: 'vector',
  topK: 3,
  scoreThreshold: 0.5,
  enableScoreThreshold: false,
  enableRerank: true,
  rerankModel: systemRerankModel.value,
  hybridMode: 'rerank',
  semanticWeight: 0.7
})

const openAdvancedSettings = () => {
  if (!selectedKnowledgeBase.value) return
  const kb = selectedKnowledgeBase.value
  // 加载当前KB设置
  advancedSettingsForm.value = {
    // 分段设置
    segmentMode: kb.segmentMode || 'general',
    segmentIdentifier: kb.segmentIdentifier || '\\n\\n',
    maxSegmentLength: kb.maxSegmentLength || 500,
    overlapLength: kb.overlapLength || 50,
    parentChunkType: kb.parentChunkType || 'paragraph',
    parentSegmentIdentifier: kb.parentSegmentIdentifier || '\\n\\n',
    parentMaxLength: kb.parentMaxLength || 500,
    childSegmentIdentifier: kb.childSegmentIdentifier || '\\n',
    childMaxLength: kb.childMaxLength || 200,
    removeExtraSpaces: kb.removeExtraSpaces !== false,
    removeUrls: kb.removeUrls !== false,
    useQaSegment: kb.useQaSegment || false,
    qaLanguage: kb.qaLanguage || 'Chinese',
    
    // 索引方式
    indexMode: kb.indexMode || 'quality',
    embeddingModel: kb.embeddingModel || systemEmbeddingModel.value,

    // 检索设置
    retrievalMode: kb.retrievalMode || 'vector',
    topK: kb.topK || 3,
    scoreThreshold: kb.scoreThreshold || 0.5,
    enableScoreThreshold: kb.enableScoreThreshold || false,
    enableRerank: kb.enableRerank !== false, // 默认为 true
    rerankModel: kb.rerankModel || systemRerankModel.value,
    hybridMode: kb.hybridMode || 'rerank',
    semanticWeight: kb.semanticWeight || 0.7
  }
  advancedSettingsDialogVisible.value = true
}

const saveAdvancedSettings = async () => {
  if (!selectedKnowledgeBase.value) return
  
  savingAdvancedSettings.value = true
  try {
    await updateKnowledgeBase(selectedKnowledgeBase.value.id, {
      // 分段设置
      segment_mode: advancedSettingsForm.value.segmentMode,
      segment_identifier: advancedSettingsForm.value.segmentIdentifier,
      max_segment_length: advancedSettingsForm.value.maxSegmentLength,
      overlap_length: advancedSettingsForm.value.overlapLength,
      parent_chunk_type: advancedSettingsForm.value.parentChunkType,
      parent_segment_identifier: advancedSettingsForm.value.parentSegmentIdentifier,
      parent_max_length: advancedSettingsForm.value.parentMaxLength,
      child_segment_identifier: advancedSettingsForm.value.childSegmentIdentifier,
      child_max_length: advancedSettingsForm.value.childMaxLength,
      remove_extra_spaces: advancedSettingsForm.value.removeExtraSpaces,
      remove_urls: advancedSettingsForm.value.removeUrls,
      use_qa_segment: advancedSettingsForm.value.useQaSegment,
      qa_language: advancedSettingsForm.value.qaLanguage,
      
      // 索引方式
      index_mode: advancedSettingsForm.value.indexMode,
      embedding_model: advancedSettingsForm.value.embeddingModel,

      // 检索设置
      retrieval_mode: advancedSettingsForm.value.retrievalMode,
      top_k: advancedSettingsForm.value.topK,
      score_threshold: advancedSettingsForm.value.scoreThreshold,
      enable_score_threshold: advancedSettingsForm.value.enableScoreThreshold,
      enable_rerank: advancedSettingsForm.value.enableRerank,
      rerank_model: advancedSettingsForm.value.rerankModel,
      hybrid_mode: advancedSettingsForm.value.hybridMode,
      semantic_weight: advancedSettingsForm.value.semanticWeight
    })
    
    ElMessage.success('设置保存成功')
    advancedSettingsDialogVisible.value = false
    // 刷新KB信息
    await loadKnowledgeBases()
    // 重新选中当前KB以更新视图
    const updatedKb = knowledgeBases.value.find(k => k.id === selectedKnowledgeBase.value?.id)
    if (updatedKb) selectedKnowledgeBase.value = updatedKb
    
  } catch (error: any) {
    console.error('保存设置失败:', error)
    ElMessage.error('保存设置失败: ' + error.message)
  } finally {
    savingAdvancedSettings.value = false
  }
}

// --- 添加文件 (Add File) ---
const addFileDialogVisible = ref(false)
const addFileUploadList = ref<File[]>([])
const addFileUploading = ref(false)
const addFileProgress = ref(0) // 总进度
const addFileStatusMessage = ref('')

const openAddFile = () => {
  addFileUploadList.value = []
  addFileProgress.value = 0
  addFileStatusMessage.value = ''
  addFileDialogVisible.value = true
}

const handleAddFileExceed = (files: File[]) => {
  addFileUploadList.value = [...files]
}

const submitAddFile = async () => {
  if (addFileUploadList.value.length === 0) {
    ElMessage.warning('请选择文件')
    return
  }
  if (!selectedKnowledgeBase.value) return
  
  addFileUploading.value = true
  addFileProgress.value = 0
  addFileStatusMessage.value = '正在准备上传...'
  
  let successCount = 0
  let failCount = 0
  const total = addFileUploadList.value.length
  
  try {
    const kbId = selectedKnowledgeBase.value.id
    
    for (let i = 0; i < total; i++) {
      const file = addFileUploadList.value[i]
      addFileStatusMessage.value = `正在上传 (${i + 1}/${total}): ${file.name}`
      try {
        const res = await uploadDocumentToKb(kbId, file)
        if (res.success) {
          successCount++
        } else {
          failCount++
          console.error(`Wait upload failed for ${file.name}: ${res.message}`)
        }
      } catch (e) {
        failCount++
        console.error(`Upload error for ${file.name}:`, e)
      }
      // 更新进度
      addFileProgress.value = Math.round(((i + 1) / total) * 100)
    }
    
    if (successCount > 0) {
      ElMessage.success(`成功上传 ${successCount} 个文件`)
      // 自动触发向量化 - 复用 startVectorize 逻辑
      // 注意：这里我们简单调用API，不展示复杂的向量化动画进度条，
      // 因为这是在详情页，卡片上的状态会自动更新
      try {
        await startVectorize(kbId)
        ElMessage.info('已触发自动向量化')
      } catch (e) {
        console.error('触发向量化失败', e)
      }
      
      // 刷新文档列表
      loadDocuments()
      addFileDialogVisible.value = false
    } else {
      ElMessage.error(`所有文件上传失败`)
    }
    
  } catch (error: any) {
    ElMessage.error('上传过程出错: ' + error.message)
  } finally {
    addFileUploading.value = false
  }
}

// 标签功能相关
interface Tag {
  id: string
  name: string
}

const allTags = ref<Tag[]>([])  // 所有可用标签
const kbTags = ref<Record<string, string[]>>({})  // 知识库ID -> 标签名称数组
const activeTagPopover = ref<string | null>(null)  // 当前打开的标签弹窗
const tagSearchQuery = ref('')  // 标签搜索关键词
const manageTagsDialogVisible = ref(false)  // 管理标签对话框
const newTagName = ref('')  // 新标签名称

// 计算过滤后的标签列表
const filteredTags = computed(() => {
  if (!tagSearchQuery.value.trim()) {
    return allTags.value
  }
  return allTags.value.filter(tag => 
    tag.name.toLowerCase().includes(tagSearchQuery.value.toLowerCase())
  )
})

// 获取知识库的标签
const getKbTags = (kbId: string): string[] => {
  return kbTags.value[kbId] || []
}

// 检查标签是否被选中
const isTagSelected = (kbId: string, tagName: string): boolean => {
  return getKbTags(kbId).includes(tagName)
}

// 切换标签弹窗
const toggleTagPopover = (kbId: string) => {
  if (activeTagPopover.value === kbId) {
    activeTagPopover.value = null
  } else {
    activeTagPopover.value = kbId
    tagSearchQuery.value = ''
  }
}

// 标签弹窗显示时
const onTagPopoverShow = (kb: KnowledgeBase) => {
  tagSearchQuery.value = ''
}

// 切换知识库标签
const toggleKbTag = (kbId: string, tagName: string) => {
  if (!kbTags.value[kbId]) {
    kbTags.value[kbId] = []
  }
  const index = kbTags.value[kbId].indexOf(tagName)
  if (index === -1) {
    kbTags.value[kbId].push(tagName)
  } else {
    kbTags.value[kbId].splice(index, 1)
  }
  // 保存到本地存储
  saveTagsToStorage()
}

// 从搜索框创建标签
const createTagFromSearch = (kbId: string) => {
  if (!tagSearchQuery.value.trim()) return
  
  const tagName = tagSearchQuery.value.trim()
  // 检查是否已存在
  if (!allTags.value.find(t => t.name === tagName)) {
    allTags.value.push({
      id: Date.now().toString(),
      name: tagName
    })
  }
  // 添加到知识库
  if (!kbTags.value[kbId]) {
    kbTags.value[kbId] = []
  }
  if (!kbTags.value[kbId].includes(tagName)) {
    kbTags.value[kbId].push(tagName)
  }
  tagSearchQuery.value = ''
  saveTagsToStorage()
}

// 打开管理标签对话框
const openManageTagsDialog = () => {
  activeTagPopover.value = null
  manageTagsDialogVisible.value = true
  newTagName.value = ''
}

// 创建新标签
const createNewTag = () => {
  if (!newTagName.value.trim()) return
  
  const tagName = newTagName.value.trim()
  if (allTags.value.find(t => t.name === tagName)) {
    ElMessage.warning('标签已存在')
    return
  }
  allTags.value.push({
    id: Date.now().toString(),
    name: tagName
  })
  newTagName.value = ''
  saveTagsToStorage()
  ElMessage.success('标签创建成功')
}

// 删除标签
const deleteTag = (tagId: string) => {
  const tag = allTags.value.find(t => t.id === tagId)
  if (!tag) return
  
  // 从所有知识库中移除该标签
  Object.keys(kbTags.value).forEach(kbId => {
    const index = kbTags.value[kbId].indexOf(tag.name)
    if (index !== -1) {
      kbTags.value[kbId].splice(index, 1)
    }
  })
  
  // 从标签列表中移除
  const index = allTags.value.findIndex(t => t.id === tagId)
  if (index !== -1) {
    allTags.value.splice(index, 1)
  }
  saveTagsToStorage()
  ElMessage.success('标签删除成功')
}

// 保存标签到本地存储
const saveTagsToStorage = () => {
  localStorage.setItem('kb_all_tags', JSON.stringify(allTags.value))
  localStorage.setItem('kb_tags', JSON.stringify(kbTags.value))
}

// 从本地存储加载标签
const loadTagsFromStorage = () => {
  try {
    const savedAllTags = localStorage.getItem('kb_all_tags')
    const savedKbTags = localStorage.getItem('kb_tags')
    if (savedAllTags) {
      allTags.value = JSON.parse(savedAllTags)
    }
    if (savedKbTags) {
      kbTags.value = JSON.parse(savedKbTags)
    }
  } catch (e) {
    console.error('加载标签失败:', e)
  }
}

// 打开知识库设置对话框
const openKbSettings = (kb: KnowledgeBase) => {
  kbSettingsForm.value = {
    id: kb.id,
    name: kb.name,
    description: kb.description || ''
  }
  kbSettingsDialogVisible.value = true
}

// 保存知识库设置
const saveKbSettings = async () => {
  if (!kbSettingsForm.value.name.trim()) {
    ElMessage.warning('请输入知识库名称')
    return
  }
  
  savingKbSettings.value = true
  try {
    await updateKnowledgeBase(kbSettingsForm.value.id, {
      name: kbSettingsForm.value.name,
      description: kbSettingsForm.value.description
    })
    ElMessage.success('保存成功')
    kbSettingsDialogVisible.value = false
    await loadKnowledgeBases()
  } catch (error) {
    console.error('保存知识库设置失败:', error)
    ElMessage.error('保存失败')
  } finally {
    savingKbSettings.value = false
  }
}

// 删除知识库
const handleDeleteKb = async (kb: KnowledgeBase) => {
  if (kb.id === 'default') {
    ElMessage.warning('默认知识库不能删除')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要删除知识库「${kb.name}」吗？删除后将无法恢复。`,
      '删除确认',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    await deleteKnowledgeBase(kb.id)
    ElMessage.success('删除成功')
    await loadKnowledgeBases()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('删除知识库失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 处理知识库卡片菜单命令
const handleKbCommand = (command: string, kb: KnowledgeBase) => {
  if (command === 'settings') {
    openKbSettings(kb)
  } else if (command === 'delete') {
    handleDeleteKb(kb)
  }
}

const selectedKnowledgeBase = ref<KnowledgeBase | null>(null)
const showCreateWizard = ref(false)
const currentStep = ref(0)
const fileInputRef = ref<HTMLInputElement | null>(null)

const wizardSteps = [
  { label: '选择数据源' },
  { label: '文本分段与清洗' },
  { label: '处理完成' }
]

const createForm = ref({
  name: '',
  description: '',
  color: '#4285f4',
  sourceType: 'file' as 'file' | 'notion' | 'web',
  webUrl: '',
  // 分段模式
  segmentMode: 'general' as 'general' | 'parent-child',
  // 通用分段设置
  segmentIdentifier: '\\n\\n',
  maxSegmentLength: 500,
  overlapLength: 50,
  // 父子分段设置
  parentChunkType: 'paragraph' as 'paragraph' | 'fulltext',
  parentSegmentIdentifier: '\\n\\n',
  parentMaxLength: 500,
  childSegmentIdentifier: '\\n',
  childMaxLength: 200,
  // 预处理规则
  removeExtraSpaces: true,
  removeUrls: true,
  // Q&A分段
  useQASegment: false,
  qaLanguage: 'Chinese',
  // 索引方式
  indexMode: 'quality' as 'quality' | 'economy',
  enableRerank: true,
  rerankModel: 'bge-reranker-v2-m3',
  // Embedding模型
  embeddingModel: 'bge-large-zh-v1.5',
  // 检索设置
  retrievalMode: 'vector' as 'vector' | 'fulltext' | 'hybrid',
  hybridMode: 'rerank' as 'weight' | 'rerank',
  semanticWeight: 0.7,
  topK: 3,
  enableScoreThreshold: false,
  scoreThreshold: 0.5
})

// 在设置对话框中预览分段（使用advancedSettingsForm）
const previewSegments = async () => {
  ElMessage.info('预览功能开发中...')
}

// 重置分段设置
const resetSegmentSettings = () => {
  if (advancedSettingsDialogVisible.value) {
    // 重置高级设置弹窗中的表单
    advancedSettingsForm.value.segmentMode = 'general'
    advancedSettingsForm.value.segmentIdentifier = '\\n\\n'
    advancedSettingsForm.value.maxSegmentLength = 500
    advancedSettingsForm.value.overlapLength = 50
    advancedSettingsForm.value.parentChunkType = 'paragraph'
    advancedSettingsForm.value.parentSegmentIdentifier = '\\n\\n'
    advancedSettingsForm.value.parentMaxLength = 500
    advancedSettingsForm.value.childSegmentIdentifier = '\\n'
    advancedSettingsForm.value.childMaxLength = 200
    advancedSettingsForm.value.removeExtraSpaces = true
    advancedSettingsForm.value.removeUrls = true
    advancedSettingsForm.value.useQaSegment = false
    advancedSettingsForm.value.qaLanguage = 'Chinese'
  } else {
    // 重置创建向导中的表单
    createForm.value.segmentMode = 'general'
    createForm.value.segmentIdentifier = '\\n\\n'
    createForm.value.maxSegmentLength = 500
    createForm.value.overlapLength = 50
    createForm.value.parentChunkType = 'paragraph'
    createForm.value.parentSegmentIdentifier = '\\n\\n'
    createForm.value.parentMaxLength = 500
    createForm.value.childSegmentIdentifier = '\\n'
    createForm.value.childMaxLength = 200
    createForm.value.removeExtraSpaces = true
    createForm.value.removeUrls = true
    createForm.value.useQASegment = false
    createForm.value.qaLanguage = 'Chinese'
  }
}

// 可折叠区域状态 - 默认全部展开
const expandedSections = ref({
  segmentSettings: true,
  indexMode: true,
  embedding: true,
  retrieval: true,
  preview: true
})

// 切换折叠状态
const toggleSection = (section: 'segmentSettings' | 'indexMode' | 'embedding' | 'retrieval' | 'preview') => {
  expandedSections.value[section] = !expandedSections.value[section]
}

// 预览文件选择
const selectedPreviewFile = ref(0)

// 当预览文件选择改变时，自动刷新预览
const onPreviewFileChange = () => {
  // 如果已经有预览内容，自动刷新
  if (segmentPreviewList.value.length > 0 || uploadedFiles.value.length > 0) {
    refreshPreview()
  }
}

const uploadedFiles = ref<File[]>([])

// 第三步处理相关
const processForm = ref({
  kbName: ''
})
const isProcessing = ref(false)
const fileProcessStatus = ref<number[]>([])
const vectorizeStatusMessage = ref('')  // 向量化状态消息
const vectorizeCompleted = ref(false)  // 向量化是否已完成
const lastCreatedKbId = ref('')  // 最后创建的知识库ID

// 动画进度相关
const animatedProgress = ref<number[]>([])  // 动画显示的进度
let progressAnimationTimer: ReturnType<typeof setInterval> | null = null
let simulatedProgress = ref(0)  // 模拟进度（当后端进度跳跃时使用）
let lastBackendProgress = ref(0)  // 上次后端进度，用于检测跳跃

// 停止进度动画
const stopProgressAnimation = () => {
  if (progressAnimationTimer) {
    clearInterval(progressAnimationTimer)
    progressAnimationTimer = null
  }
}

// 启动平滑进度动画
const startProgressAnimation = () => {
  stopProgressAnimation()
  simulatedProgress.value = 0
  lastBackendProgress.value = 0
  
  // 每30ms更新一次动画进度，实现更平滑的效果
  progressAnimationTimer = setInterval(() => {
    const targetProgress = fileProcessStatus.value
    const currentAnimated = animatedProgress.value
    
    // 确保数组长度一致
    while (currentAnimated.length < targetProgress.length) {
      currentAnimated.push(0)
    }
    
    let allReached = true
    for (let i = 0; i < targetProgress.length; i++) {
      const backendTarget = targetProgress[i] ?? 0
      const current = currentAnimated[i] ?? 0
      
      // 检测后端进度是否有大幅跳跃（超过20%）
      const progressJump = backendTarget - lastBackendProgress.value
      const isLargeJump = progressJump > 20
      
      // 计算有效目标进度
      let effectiveTarget = backendTarget
      
      if (isLargeJump && current < backendTarget - 10) {
        // 后端进度跳跃太大，使用模拟进度平滑过渡
        // 每次增加3%，确保动画流畅
        simulatedProgress.value = Math.min(backendTarget, simulatedProgress.value + 3)
        effectiveTarget = simulatedProgress.value
      } else if (backendTarget === 100 && current < 85) {
        // 后端已完成但动画还没到85%，使用模拟进度平滑过渡
        simulatedProgress.value = Math.min(100, simulatedProgress.value + 4)
        effectiveTarget = simulatedProgress.value
      } else {
        // 正常跟随后端进度
        effectiveTarget = backendTarget
        // 同步模拟进度
        simulatedProgress.value = Math.max(simulatedProgress.value, backendTarget)
      }
      
      if (current < effectiveTarget) {
        // 平滑增加，根据差距动态调整增量
        const diff = effectiveTarget - current
        // 差距越大，增量越大，但最大不超过5%，最小0.5%
        const increment = Math.min(5, Math.max(0.5, diff * 0.15))
        currentAnimated[i] = Math.min(effectiveTarget, current + increment)
        allReached = false
      } else if (current > effectiveTarget) {
        currentAnimated[i] = effectiveTarget
      }
      
      // 检查是否达到最终目标
      if (Math.abs(currentAnimated[i] - backendTarget) > 0.5) {
        allReached = false
      }
    }
    
    // 更新上次后端进度
    if (targetProgress.length > 0) {
      lastBackendProgress.value = targetProgress[0] ?? 0
    }
    
    // 触发响应式更新
    animatedProgress.value = [...currentAnimated]
    
    // 如果所有进度都达到目标且处理完成，停止动画
    if (allReached && !isProcessing.value) {
      // 确保最终值是100%
      animatedProgress.value = targetProgress.map(() => 100)
      stopProgressAnimation()
    }
  }, 30)  // 更快的更新频率
}

// 获取文件进度的辅助函数
const getFileProgress = (index: number): number => {
  const progress = fileProcessStatus.value[index] ?? 0
  return progress
}

// 计算属性：文件进度列表（使用动画进度）
const fileProgressList = computed(() => {
  // 使用动画进度而不是原始进度
  if (animatedProgress.value.length > 0) {
    return animatedProgress.value.map(p => Math.round(p))
  }
  
  // 回退到原始进度
  return uploadedFiles.value.map((_, index) => {
    const progress = fileProcessStatus.value[index] ?? 0
    return progress
  })
})

// 监听 fileProcessStatus 变化
watch(fileProcessStatus, (newVal, oldVal) => {
  console.log('[WATCH] fileProcessStatus changed:', JSON.stringify(oldVal), '->', JSON.stringify(newVal))
}, { deep: true })

// 监听 isProcessing 变化，启动/停止动画
watch(isProcessing, (newVal, oldVal) => {
  console.log('[WATCH] isProcessing changed:', oldVal, '->', newVal)
  if (newVal) {
    // 开始处理，初始化动画进度为0并启动动画
    // 动画会平滑地增加到目标进度
    animatedProgress.value = uploadedFiles.value.map(() => 0)
    startProgressAnimation()
  } else {
    // 处理完成，让动画继续运行直到达到100%
    // 不要立即停止动画，让它平滑过渡到100%
    // 动画会在 startProgressAnimation 中自动停止
  }
})

// 获取文件图标类
const getFileIconClass = (filename: string) => {
  const ext = filename.toLowerCase().split('.').pop()
  if (ext === 'pdf') return 'pdf-icon'
  if (ext === 'docx' || ext === 'doc') return 'word-icon'
  if (ext === 'xlsx' || ext === 'xls') return 'excel-icon'
  return 'text-icon'
}

// 获取预处理规则文本
const getPreprocessRules = () => {
  const rules = []
  if (createForm.value.removeExtraSpaces) rules.push('替换连续的空格')
  if (createForm.value.removeUrls) rules.push('删除特殊字符和停用')
  return rules.length > 0 ? rules.join('、') : '无'
}

// 获取检索模式文本
const getRetrievalModeText = () => {
  if (createForm.value.retrievalMode === 'vector') return '向量检索'
  if (createForm.value.retrievalMode === 'fulltext') return '全文检索'
  return '混合检索'
}

// 显示API对话框
const showApiView = ref(false)
const activeTocItem = ref('auth')
const apiBaseUrl = ref('/api/v1')

const showApiDialog = () => {
  showApiView.value = true
  activeTocItem.value = 'auth'
}

const closeApiView = () => {
  showApiView.value = false
}

const copyApiEndpoint = () => {
  navigator.clipboard.writeText(apiBaseUrl.value)
  ElMessage.success('API 地址已复制')
}

const openApiPlayground = () => {
  window.open(`${apiBaseUrl.value}/docs`, '_blank')
}

const openApiDocs = () => {
  window.open(`${apiBaseUrl.value}/redoc`, '_blank')
}

const scrollToSection = (sectionId: string) => {
  activeTocItem.value = sectionId
  const element = document.getElementById(sectionId)
  if (element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

// 完成并前往知识库
const finishAndGotoKb = async () => {
  await finishCreate()
  // finishCreate 已经会关闭向导并返回列表
  // 如果需要直接进入新创建的知识库详情，可以在这里处理
}

// 向量化完成后，用户点击"完成"按钮
const confirmVectorizeComplete = async () => {
  // 如果还在处理中，先等待完成
  if (isProcessing.value) {
    ElMessage.info('正在处理中，请稍候...')
    return
  }
  
  // 停止动画
  stopProgressAnimation()
  
  // 检查是否修改了知识库名称，如果修改了则更新
  if (lastCreatedKbId.value && processForm.value.kbName) {
    try {
      // 直接更新知识库名称，不需要先检查当前名称
      // 因为用户可能在向导中修改了名称
      await updateKnowledgeBase(lastCreatedKbId.value, {
        name: processForm.value.kbName
      })
      console.log('[CONFIRM] 知识库名称已更新:', processForm.value.kbName)
    } catch (error) {
      console.error('更新知识库名称失败:', error)
      // 不阻止流程继续
    }
  }
  
  showCreateWizard.value = false
  vectorizeCompleted.value = false
  vectorizeStatusMessage.value = ''
  
  // 刷新知识库列表
  await loadKnowledgeBases()
  
  // 跳转到新创建的知识库
  if (lastCreatedKbId.value) {
    const kb = knowledgeBases.value.find(k => k.id === lastCreatedKbId.value)
    if (kb) selectKnowledgeBase(kb)
  }
  
  // 清理状态
  uploadedFiles.value = []
  lastCreatedKbId.value = ''
  fileProcessStatus.value = []
  animatedProgress.value = []
}

// 向量化进度轮询定时器
let vectorizePollingTimer: ReturnType<typeof setInterval> | null = null

// 停止向量化进度轮询
const stopVectorizePolling = () => {
  if (vectorizePollingTimer) {
    clearInterval(vectorizePollingTimer)
    vectorizePollingTimer = null
  }
}

// 开始文件处理（显示初始状态，实际处理在finishCreate中）
const simulateFileProcessing = () => {
  console.log('[SIMULATE] simulateFileProcessing 被调用')
  isProcessing.value = true
  // 初始化所有文件状态为0（等待处理）
  fileProcessStatus.value = uploadedFiles.value.map(() => 0)
  console.log('[SIMULATE] 自动调用 finishCreate')
  // 自动开始处理
  finishCreate()
}

// 分段预览相关
const previewLoading = ref(false)

// 结构化分段类型
interface StructuredSegment {
  title: string
  content: string
  type: string
  char_count: number
  token_count: number
}

const segmentPreviewList = ref<StructuredSegment[]>([])

const averageSegmentLength = computed(() => {
  if (segmentPreviewList.value.length === 0) return 0
  const total = segmentPreviewList.value.reduce((sum, s) => sum + s.char_count, 0)
  return Math.round(total / segmentPreviewList.value.length)
})

// 检测当前选中的文件是否为PDF
const isPdfFile = computed(() => {
  if (uploadedFiles.value.length === 0) return false
  const fileIndex = selectedPreviewFile.value || 0
  const file = uploadedFiles.value[fileIndex]
  return file && file.name.toLowerCase().endsWith('.pdf')
})

// 刷新预览
const refreshPreview = async () => {
  if (uploadedFiles.value.length === 0) {
    ElMessage.warning('请先上传文件')
    return
  }
  
  previewLoading.value = true
  try {
    // 读取选中的文件内容进行预览
    const fileIndex = selectedPreviewFile.value || 0
    const file = uploadedFiles.value[fileIndex]
    
    // 获取左侧设置的token参数
    const maxTokens = createForm.value.maxSegmentLength || 500
    const overlapTokens = createForm.value.overlapLength || 50
    
    // 估算token的辅助函数
    const estimateTokens = (str: string): number => {
      let chinese = 0, english = 0, other = 0
      for (const char of str) {
        if (/[\u4e00-\u9fff]/.test(char)) chinese++
        else if (/[a-zA-Z]/.test(char)) english++
        else other++
      }
      return Math.ceil(chinese * 0.6 + english * 0.3 + other * 0.2) + 1
    }
    
    // 将token转换为字符数（用于分割）
    const tokensToChars = (tokens: number, sample: string): number => {
      const chineseRatio = (sample.match(/[\u4e00-\u9fff]/g) || []).length / Math.max(sample.length, 1)
      if (chineseRatio > 0.5) return Math.floor(tokens * 1.67)
      return Math.floor(tokens * 3.3)
    }
    
    // 智能分段函数
    const smartSegment = (text: string): StructuredSegment[] => {
      const segments: StructuredSegment[] = []
      const maxChars = tokensToChars(maxTokens, text.slice(0, 1000))
      
      // 标题匹配模式
      const titlePatterns = [
        /^第[一二三四五六七八九十\d]+[章节条款]/,
        /^[一二三四五六七八九十]+[、.．]/,
        /^[\d]+[、.．\s]/,
        /^[（\(][一二三四五六七八九十\d]+[）\)]/,
      ]
      
      // 按双换行分割
      const paragraphs = text.split(/\n\s*\n/).filter(p => p.trim())
      
      let currentSegment = { title: '', content: [] as string[], type: 'paragraph' }
      let currentLength = 0
      
      for (const para of paragraphs) {
        const trimmedPara = para.trim()
        if (!trimmedPara) continue
        
        // 检查是否为标题
        const isTitle = titlePatterns.some(p => p.test(trimmedPara)) && trimmedPara.length < 100
        
        if (isTitle) {
          // 保存之前的segment
          if (currentSegment.content.length > 0) {
            const contentText = currentSegment.content.join('\n\n')
            segments.push({
              title: currentSegment.title,
              content: contentText,
              type: 'section',
              char_count: contentText.length,
              token_count: estimateTokens(contentText)
            })
          }
          currentSegment = { title: trimmedPara, content: [], type: 'section' }
          currentLength = 0
        } else {
          // 检查是否需要开始新段
          if (currentLength + trimmedPara.length > maxChars && currentSegment.content.length > 0) {
            const contentText = currentSegment.content.join('\n\n')
            segments.push({
              title: currentSegment.title,
              content: contentText,
              type: 'paragraph',
              char_count: contentText.length,
              token_count: estimateTokens(contentText)
            })
            currentSegment = { title: '', content: [trimmedPara], type: 'paragraph' }
            currentLength = trimmedPara.length
          } else {
            currentSegment.content.push(trimmedPara)
            currentLength += trimmedPara.length
          }
        }
      }
      
      // 保存最后一个segment
      if (currentSegment.content.length > 0) {
        const contentText = currentSegment.content.join('\n\n')
        segments.push({
          title: currentSegment.title,
          content: contentText,
          type: currentSegment.type,
          char_count: contentText.length,
          token_count: estimateTokens(contentText)
        })
      } else if (currentSegment.title) {
        segments.push({
          title: '',
          content: currentSegment.title,
          type: 'paragraph',
          char_count: currentSegment.title.length,
          token_count: estimateTokens(currentSegment.title)
        })
      }
      
      // 如果没有分段，把整个文本作为一个段
      if (segments.length === 0 && text.trim()) {
        segments.push({
          title: '',
          content: text.trim(),
          type: 'paragraph',
          char_count: text.trim().length,
          token_count: estimateTokens(text.trim())
        })
      }
      
      return segments
    }
    
    // 检查是否为需要后端解析的文件类型（PDF/DOCX）
    const needServerParse = file.name.toLowerCase().endsWith('.pdf') || 
                           file.name.toLowerCase().endsWith('.docx')
    
    if (needServerParse) {
      // 尝试调用后端API，设置10秒超时
      try {
        const { parseDocumentStructured } = await import('@/api/document')
        
        // 创建超时Promise
        const timeoutPromise = new Promise((_, reject) => {
          setTimeout(() => reject(new Error('请求超时')), 10000)
        })
        
        const result = await Promise.race([
          parseDocumentStructured(file, maxTokens, overlapTokens),
          timeoutPromise
        ]) as any
        
        if (!result.success) {
          throw new Error(result.error || '文档解析失败')
        }
        
        segmentPreviewList.value = result.segments
      } catch (apiError: any) {
        console.error('API调用失败，使用简单预览:', apiError)
        // 后端不可用时，显示提示并使用简单文本预览
        ElMessage.warning('后端服务响应慢，使用简化预览模式')
        
        // 对于PDF，显示提示信息
        segmentPreviewList.value = [{
          title: '预览提示',
          content: `文件: ${file.name}\n\n由于后端服务响应较慢，PDF/DOCX文件暂时无法预览。\n\n请确保后端服务正常运行后重试，或者先上传TXT/MD等文本文件进行预览。`,
          type: 'info',
          char_count: 0,
          token_count: 0
        }]
      }
    } else {
      // 文本文件使用前端分段逻辑
      let text = await file.text()
      
      // 应用预处理规则
      if (createForm.value.removeExtraSpaces) {
        text = text.replace(/\s+/g, ' ')
      }
      if (createForm.value.removeUrls) {
        text = text.replace(/https?:\/\/[^\s]+/g, '')
        text = text.replace(/[\w.-]+@[\w.-]+\.\w+/g, '')
      }
      
      // 使用智能分段
      const segments = smartSegment(text)
      segmentPreviewList.value = segments
    }
  } catch (error) {
    console.error('预览生成失败:', error)
    ElMessage.error('预览生成失败')
  } finally {
    previewLoading.value = false
  }
}

const qualityModeSelected = computed(() => {
  return createForm.value.indexMode === 'quality'
})

const canProceed = computed(() => {
  if (currentStep.value === 0) {
    // 文件类型始终允许下一步（可以不上传文件）
    if (createForm.value.sourceType === 'file') return true
    if (createForm.value.sourceType === 'web') return !!createForm.value.webUrl
    return true
  }
  return true
})

const startCreateWizard = () => {
  showCreateWizard.value = true
  currentStep.value = 0
  uploadedFiles.value = []
  segmentPreviewList.value = []
  selectedPreviewFile.value = 0
  createForm.value = { 
    name: '', 
    description: '', 
    color: '#4285f4', 
    sourceType: 'file', 
    webUrl: '', 
    segmentMode: 'general',
    segmentIdentifier: '\\n\\n',
    maxSegmentLength: 500,
    overlapLength: 50,
    parentChunkType: 'paragraph',
    parentSegmentIdentifier: '\\n\\n',
    parentMaxLength: 500,
    childSegmentIdentifier: '\\n',
    childMaxLength: 200,
    removeExtraSpaces: true,
    removeUrls: true,
    useQASegment: false,
    qaLanguage: 'Chinese',
    indexMode: 'quality',
    enableRerank: true,
    embeddingModel: systemEmbeddingModel.value,
    rerankModel: systemRerankModel.value,
    retrievalMode: 'vector',
    hybridMode: 'rerank',
    semanticWeight: 0.7,
    topK: 3,
    enableScoreThreshold: false,
    scoreThreshold: 0.5
  }
}

const cancelCreate = () => { showCreateWizard.value = false }

const nextStep = () => { 
  if (currentStep.value < wizardSteps.length - 1) {
    currentStep.value++
    // 进入第三步时初始化处理
    if (currentStep.value === 2) {
      // 设置默认知识库名称
      processForm.value.kbName = uploadedFiles.value[0]?.name?.replace(/\.[^/.]+$/, '') || '新知识库'
      // 开始模拟文件处理
      simulateFileProcessing()
    }
  }
}
const prevStep = () => { if (currentStep.value > 0) currentStep.value-- }

// 空知识库弹窗
const emptyKbDialogVisible = ref(false)
const emptyKbForm = ref({ name: '' })

const skipToEmpty = () => {
  emptyKbForm.value.name = ''
  emptyKbDialogVisible.value = true
}

const confirmCreateEmptyKb = async () => {
  if (!emptyKbForm.value.name.trim()) {
    ElMessage.warning('请输入知识库名称')
    return
  }
  try {
    const res = await createKnowledgeBase({
      name: emptyKbForm.value.name.trim(),
      color: '#4285f4'
    })
    const newKb: KnowledgeBase = { 
      id: res.id, 
      name: res.name, 
      description: res.description || '', 
      color: res.color, 
      documentCount: res.documentCount, 
      vectorCount: res.vectorCount, 
      updatedAt: res.updatedAt,
      createdAt: res.createdAt 
    }
    knowledgeBases.value.push(newKb)
    emptyKbDialogVisible.value = false
    showCreateWizard.value = false
    ElMessage.success('空知识库创建成功')
  } catch (error: any) {
    ElMessage.error('创建知识库失败: ' + (error.message || '未知错误'))
  }
}

const finishCreate = async () => {
  console.log('[FINISH] ========== finishCreate 开始 ==========')
  console.log('[FINISH] uploadedFiles.value:', uploadedFiles.value)
  console.log('[FINISH] uploadedFiles.value.length:', uploadedFiles.value.length)
  try {
    // 开始处理
    isProcessing.value = true
    console.log('[FINISH] 设置 isProcessing = true')
    fileProcessStatus.value = uploadedFiles.value.map(() => 0)
    console.log('[FINISH] 初始化 fileProcessStatus:', fileProcessStatus.value)
    
    // 调用后端API创建知识库，传递所有设置
    const res = await createKnowledgeBase({
      name: processForm.value.kbName || uploadedFiles.value[0]?.name?.replace(/\.[^/.]+$/, '') || '新知识库',
      description: '',
      color: createForm.value.color,
      // 分段设置
      segment_mode: createForm.value.segmentMode,
      segment_identifier: createForm.value.segmentIdentifier,
      max_segment_length: createForm.value.maxSegmentLength,
      overlap_length: createForm.value.overlapLength,
      parent_chunk_type: createForm.value.parentChunkType,
      parent_segment_identifier: createForm.value.parentSegmentIdentifier,
      parent_max_length: createForm.value.parentMaxLength,
      child_segment_identifier: createForm.value.childSegmentIdentifier,
      child_max_length: createForm.value.childMaxLength,
      remove_extra_spaces: createForm.value.removeExtraSpaces,
      remove_urls: createForm.value.removeUrls,
      use_qa_segment: createForm.value.useQASegment,
      qa_language: createForm.value.qaLanguage,
      // 索引方式
      index_mode: createForm.value.indexMode,
      embedding_model: createForm.value.embeddingModel,
      // 检索设置
      retrieval_mode: createForm.value.retrievalMode,
      enable_rerank: createForm.value.enableRerank,
      rerank_model: createForm.value.rerankModel,
      top_k: createForm.value.topK,
      enable_score_threshold: createForm.value.enableScoreThreshold,
      score_threshold: createForm.value.scoreThreshold,
      hybrid_mode: createForm.value.hybridMode,
      semantic_weight: createForm.value.semanticWeight
    })
    
    // 保存创建的知识库ID
    lastCreatedKbId.value = res.id
    
    // 上传文件到知识库
    if (uploadedFiles.value.length > 0) {
      let successCount = 0
      let failCount = 0
      const totalFiles = uploadedFiles.value.length
      
      // 初始化进度数组
      fileProcessStatus.value = uploadedFiles.value.map(() => 0)
      console.log('[UPLOAD] 初始化进度数组:', fileProcessStatus.value)
      
      for (let i = 0; i < uploadedFiles.value.length; i++) {
        const file = uploadedFiles.value[i]
        try {
          // 更新当前文件状态为上传中（30%表示上传中）
          // 使用 splice 确保触发响应式更新
          const newStatus = [...fileProcessStatus.value]
          newStatus[i] = 30
          fileProcessStatus.value = newStatus
          console.log(`[UPLOAD] 文件 ${i} 开始上传，进度设为30%`)
          
          const uploadRes = await uploadDocumentToKb(res.id, file)
          
          if (uploadRes.success) {
            successCount++
            // 上传成功，设置为100%（但稍后会被向量化进度覆盖）
            const successStatus = [...fileProcessStatus.value]
            successStatus[i] = 100
            fileProcessStatus.value = successStatus
            console.log(`[UPLOAD] 文件 ${i} 上传成功，进度设为100%`)
          } else {
            failCount++
            // 上传失败，保持在30%并显示错误
            console.error(`上传文件 ${file.name} 失败: ${uploadRes.message}`)
          }
        } catch (uploadError: any) {
          failCount++
          console.error(`上传文件 ${file.name} 失败:`, uploadError)
        }
      }
      
      // 如果有文件上传成功，启动向量化任务并轮询状态
      if (successCount > 0) {
        console.log('[VECTORIZE] 有文件上传成功，准备启动向量化')
        console.log('[VECTORIZE] successCount:', successCount)
        try {
          // 启动向量化任务
          vectorizeStatusMessage.value = '正在启动向量化任务...'
          console.log('[VECTORIZE] 调用 startVectorize API, kb_id:', res.id)
          const vectorizeRes = await startVectorize(res.id)
          console.log('[VECTORIZE] 向量化启动响应:', JSON.stringify(vectorizeRes))
          
          // 只要启动成功就开始轮询，不管total是多少
          if (vectorizeRes.success) {
            console.log('[VECTORIZE] 向量化启动成功，开始轮询')
            
            // 初始进度从0%开始
            console.log('[DEBUG] 初始化进度, uploadedFiles.length=', uploadedFiles.value.length)
            const initialStatus = uploadedFiles.value.map(() => 0)
            console.log('[DEBUG] 初始进度数组:', initialStatus)
            fileProcessStatus.value = initialStatus
            animatedProgress.value = uploadedFiles.value.map(() => 0)
            console.log('[DEBUG] fileProcessStatus 设置后:', fileProcessStatus.value)
            
            // 设置处理状态（这会触发 watch 启动动画）
            isProcessing.value = true
            vectorizeStatusMessage.value = '正在进行向量化处理...'
            ElMessage.info('正在进行向量化处理...')
            
            // 确保动画已启动
            startProgressAnimation()
            
            const pollVectorizeStatus = async () => {
              console.log('[POLL] ========== 轮询开始 ==========')
              console.log('[POLL] kb_id:', res.id)
              console.log('[POLL] 当前 uploadedFiles.length:', uploadedFiles.value.length)
              console.log('[POLL] 当前 fileProcessStatus:', JSON.stringify(fileProcessStatus.value))
              try {
                console.log('[POLL] 调用 getVectorizeStatus API...')
                const status = await getVectorizeStatus(res.id)
                console.log('[POLL] API 响应成功:', JSON.stringify(status))
                
                // 根据新的状态字段显示更详细的进度
                const stageMessages: Record<string, string> = {
                  'waiting': '等待处理',
                  'parsing': '解析文档',
                  'cleaning': '清洗文本',
                  'splitting': '分段处理',
                  'indexing': '向量化中',
                  'processing': '处理中'
                }
                
                if (status.status === 'completed') {
                  stopVectorizePolling()
                  isProcessing.value = false
                  // 更新所有文件状态为100%
                  const newStatus = uploadedFiles.value.map(() => 100)
                  console.log('[DEBUG] 完成，设置进度为:', newStatus)
                  fileProcessStatus.value = newStatus
                  
                  // 先设置完成状态
                  vectorizeCompleted.value = true
                  console.log('[DEBUG] 设置 vectorizeCompleted = true, 当前值:', vectorizeCompleted.value)
                  
                  // 使用 nextTick 确保状态更新后再设置消息
                  await nextTick()
                  
                  if (status.failed > 0) {
                    vectorizeStatusMessage.value = `向量化完成: ${status.processed} 个向量成功, ${status.failed} 个失败`
                    ElMessage.warning(`向量化完成: ${status.processed} 个向量成功, ${status.failed} 个失败`)
                  } else {
                    // status.total 是文档数，status.processed 是向量数
                    const docCount = status.total || uploadedFiles.value.length
                    vectorizeStatusMessage.value = `向量化完成: ${docCount} 个文档已处理，生成 ${status.processed} 个向量`
                    ElMessage.success(`向量化完成: ${docCount} 个文档已处理，生成 ${status.processed} 个向量`)
                  }
                  lastCreatedKbId.value = res.id
                } else if (status.status === 'failed') {
                  stopVectorizePolling()
                  isProcessing.value = false
                  vectorizeStatusMessage.value = status.message || '向量化失败'
                  ElMessage.error(`向量化失败: ${status.message}`)
                  // 标记向量化已完成（失败），等待用户点击"完成"按钮
                  vectorizeCompleted.value = true
                  lastCreatedKbId.value = res.id
                } else {
                  // 显示详细进度信息，更新UI进度
                  const stageName = stageMessages[status.stage] || stageMessages[status.status] || '处理中'
                  const percentage = status.percentage || 0
                  const progressMsg = status.message || `${stageName} (${percentage.toFixed(1)}%)`
                  vectorizeStatusMessage.value = progressMsg
                  console.log(`[POLL] 向量化进度: percentage=${percentage}, stage=${status.stage}`)
                  
                  // 更新文件进度条显示（基于向量化进度）
                  // 进度从0%开始，直接使用后端返回的百分比
                  const mappedProgress = Math.min(99, percentage)  // 最大99%，完成时才设为100%
                  console.log(`[POLL] 计算映射进度: mappedProgress=${mappedProgress}`)
                  const newStatus = uploadedFiles.value.map(() => Math.round(mappedProgress))
                  console.log(`[POLL] 新进度数组: newStatus=`, newStatus)
                  console.log(`[POLL] uploadedFiles.length=${uploadedFiles.value.length}`)
                  console.log(`[POLL] 更新前 fileProcessStatus=`, JSON.stringify(fileProcessStatus.value))
                  fileProcessStatus.value = newStatus
                  console.log(`[POLL] 更新后 fileProcessStatus=`, JSON.stringify(fileProcessStatus.value))
                }
              } catch (e) {
                console.error('[POLL] 获取向量化状态失败:', e)
                console.error('[POLL] 错误详情:', JSON.stringify(e, Object.getOwnPropertyNames(e)))
                vectorizeStatusMessage.value = '获取状态失败，正在重试...'
              }
              console.log('[POLL] ========== 轮询结束 ==========')
            }
            
            // 每2秒轮询一次
            vectorizePollingTimer = setInterval(pollVectorizeStatus, 2000)
            // 立即执行一次
            pollVectorizeStatus()
          } else {
            // 向量化启动失败，显示错误消息
            isProcessing.value = false
            vectorizeStatusMessage.value = vectorizeRes.message || '向量化启动失败'
            fileProcessStatus.value = uploadedFiles.value.map(() => 100)
            ElMessage.warning(vectorizeRes.message || '向量化启动失败')
          }
        } catch (vectorizeError: any) {
          console.error('启动向量化失败:', vectorizeError)
          isProcessing.value = false
          vectorizeStatusMessage.value = '启动向量化失败: ' + (vectorizeError.message || '未知错误')
          fileProcessStatus.value = uploadedFiles.value.map(() => 100)
          ElMessage.error('启动向量化失败: ' + (vectorizeError.message || '未知错误'))
        }
      } else {
        // 没有文件上传成功，处理完成
        isProcessing.value = false
      }
      
      if (failCount > 0) {
        ElMessage.warning(`知识库创建成功，${successCount} 个文件上传成功，${failCount} 个文件上传失败`)
      } else {
        ElMessage.success(`知识库创建成功，${successCount} 个文件已上传`)
      }
    } else {
      isProcessing.value = false
      ElMessage.success('知识库创建成功')
    }
    
    // 添加到本地列表
    const newKb: KnowledgeBase = {
      id: res.id,
      name: res.name,
      description: res.description || '',
      color: res.color,
      documentCount: uploadedFiles.value.length,
      vectorCount: res.vectorCount,
      updatedAt: res.updatedAt,
      createdAt: res.createdAt
    }
    knowledgeBases.value.push(newKb)
    
    // 不自动关闭向导，等待用户点击"保存并前往文档"按钮
    // 向量化完成后会设置 vectorizeCompleted = true，用户点击按钮后才关闭
    console.log('[FINISH] 知识库已添加到列表，等待用户点击按钮完成')
    
  } catch (error: any) {
    isProcessing.value = false
    ElMessage.error('创建知识库失败: ' + (error.message || '未知错误'))
  }
}

const triggerFileUpload = () => { fileInputRef.value?.click() }

const handleFileSelect = (e: Event) => {
  const input = e.target as HTMLInputElement
  if (input.files) { uploadedFiles.value.push(...Array.from(input.files)) }
}

const handleFileDrop = (e: DragEvent) => {
  if (e.dataTransfer?.files) { uploadedFiles.value.push(...Array.from(e.dataTransfer.files)) }
}

const removeFile = (index: number) => { uploadedFiles.value.splice(index, 1) }

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

// 其他原有功能
const loading = ref(false)
const documents = ref<DocumentListItem[]>([])
const filters = ref({ source_type: '', status: '', search: '' })
const indexDialogVisible = ref(false)
const indexForm = ref({ limit: 100 })
const indexing = ref(false)
const previewDialogVisible = ref(false)
const previewDoc = ref<DocumentListItem | null>(null)
const previewContent = ref('')
const previewExternalLinks = ref<string[]>([])
const previewImages = ref<string[]>([])
const loadingContent = ref(false)

// 文档标题编辑
const editingDocId = ref<number | null>(null)
const editingDocTitle = ref('')
const titleInputRef = ref<any>(null)

// 分页相关
const currentPage = ref(1)
const pageSize = ref(10)

// 添加文件向导步骤
const addFileWizardStep = ref(1)
const addFileSettings = ref({
  segmentIdentifier: '\n\n',
  maxSegmentLength: 500,
  overlapLength: 50,
  removeExtraSpaces: true,
  removeUrls: true
})

// 关闭添加文件向导
const closeAddFileWizard = () => {
  addFileDialogVisible.value = false
  addFileWizardStep.value = 1
  addFileProgress.value = 0
  addFileUploadList.value = []
  addFileSettings.value = {
    segmentIdentifier: '\n\n',
    maxSegmentLength: 500,
    overlapLength: 50,
    removeExtraSpaces: true,
    removeUrls: true
  }
}

// 文档选择相关
const selectedDocIds = ref<number[]>([])

// 禁用的文档ID列表
const disabledDocIds = ref<number[]>([])

// 分页后的文档列表
const paginatedDocuments = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return documents.value.slice(start, end)
})

// 计算是否全选
const isAllSelected = computed(() => {
  if (paginatedDocuments.value.length === 0) return false
  return paginatedDocuments.value.every(doc => selectedDocIds.value.includes(doc.id))
})

// 计算是否部分选中
const isIndeterminate = computed(() => {
  const selectedCount = paginatedDocuments.value.filter(doc => selectedDocIds.value.includes(doc.id)).length
  return selectedCount > 0 && selectedCount < paginatedDocuments.value.length
})

// 切换全选
const toggleSelectAll = (val: boolean) => {
  if (val) {
    // 全选当前页
    paginatedDocuments.value.forEach(doc => {
      if (!selectedDocIds.value.includes(doc.id)) {
        selectedDocIds.value.push(doc.id)
      }
    })
  } else {
    // 取消当前页选择
    paginatedDocuments.value.forEach(doc => {
      const index = selectedDocIds.value.indexOf(doc.id)
      if (index !== -1) {
        selectedDocIds.value.splice(index, 1)
      }
    })
  }
}

// 切换单个文档选择
const toggleSelectDoc = (docId: number) => {
  const index = selectedDocIds.value.indexOf(docId)
  if (index === -1) {
    selectedDocIds.value.push(docId)
  } else {
    selectedDocIds.value.splice(index, 1)
  }
}

// 清除选择
const clearSelection = () => {
  selectedDocIds.value = []
}

// 批量启用
const batchEnable = () => {
  // 从禁用列表中移除选中的文档
  disabledDocIds.value = disabledDocIds.value.filter(
    id => !selectedDocIds.value.includes(id)
  )
  ElMessage.success(`已启用 ${selectedDocIds.value.length} 个文档`)
  clearSelection()
}

// 批量禁用
const batchDisable = () => {
  // 添加选中的文档到禁用列表
  selectedDocIds.value.forEach(id => {
    if (!disabledDocIds.value.includes(id)) {
      disabledDocIds.value.push(id)
    }
  })
  ElMessage.success(`已禁用 ${selectedDocIds.value.length} 个文档`)
  clearSelection()
}

// 切换单个文档的启用状态
const toggleDocEnabled = (docId: number) => {
  const index = disabledDocIds.value.indexOf(docId)
  if (index === -1) {
    disabledDocIds.value.push(docId)
  } else {
    disabledDocIds.value.splice(index, 1)
  }
}

// 判断文档是否被禁用
const isDocDisabled = (docId: number) => {
  return disabledDocIds.value.includes(docId)
}

// 获取文档的向量化状态
const getDocVectorStatus = (doc: any) => {
  // 如果文档被禁用，返回不可用
  if (isDocDisabled(doc.id)) {
    return { status: 'disabled', text: '不可用', class: 'unavailable' }
  }
  
  // 根据文档的status字段判断向量化状态
  const status = doc.status || doc.indexing_status || 'indexed'
  
  if (status === 'pending' || status === 'waiting') {
    return { status: 'pending', text: '待向量化', class: 'pending' }
  } else if (status === 'indexing' || status === 'processing' || status === 'vectorizing') {
    return { status: 'indexing', text: '正在向量化', class: 'indexing' }
  } else if (status === 'indexed' || status === 'completed' || status === 'available') {
    return { status: 'indexed', text: '可用', class: 'available' }
  } else if (status === 'error' || status === 'failed') {
    return { status: 'error', text: '向量化失败', class: 'error' }
  }
  
  // 默认返回可用
  return { status: 'indexed', text: '可用', class: 'available' }
}

// 批量归档
const batchArchive = () => {
  ElMessage.success(`已归档 ${selectedDocIds.value.length} 个文档`)
  clearSelection()
}

// 批量删除
const batchDelete = async () => {
  if (!selectedKnowledgeBase.value) {
    ElMessage.warning('请先选择知识库')
    return
  }
  
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedDocIds.value.length} 个文档吗？此操作不可恢复。`,
      '批量删除确认',
      { type: 'warning' }
    )
    
    // 批量调用删除 API
    const deletePromises = selectedDocIds.value.map(docId => 
      deleteDocumentFromKb(selectedKnowledgeBase.value!.id, docId)
    )
    
    const results = await Promise.allSettled(deletePromises)
    
    // 统计成功和失败的数量
    const successCount = results.filter(r => r.status === 'fulfilled').length
    const failedCount = results.filter(r => r.status === 'rejected').length
    
    if (failedCount === 0) {
      ElMessage.success(`已成功删除 ${successCount} 个文档`)
    } else if (successCount === 0) {
      ElMessage.error(`删除失败，${failedCount} 个文档删除失败`)
    } else {
      ElMessage.warning(`删除完成：${successCount} 个成功，${failedCount} 个失败`)
    }
    
    clearSelection()
    loadDocuments()
  } catch {}
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
}

const handlePageChange = (page: number) => {
  currentPage.value = page
}

const selectKnowledgeBase = (kb: KnowledgeBase) => { 
  // 跳转到知识库详情页
  router.push(`/knowledge/${kb.id}`)
}
const backToList = () => { 
  selectedKnowledgeBase.value = null 
  router.push('/knowledge')
}

const loadDocuments = async () => {
  loading.value = true
  try {
    const params: any = { limit: 1000 }
    if (filters.value.source_type) params.source_type = filters.value.source_type
    // 按知识库ID过滤文档
    if (selectedKnowledgeBase.value) {
      params.knowledge_base_id = selectedKnowledgeBase.value.id
    }
    const res = await getDocuments(params)
    documents.value = res.documents
    if (selectedKnowledgeBase.value) selectedKnowledgeBase.value.documentCount = res.total
  } catch (error: any) {
    ElMessage.error('加载失败')
  } finally { loading.value = false }
}

const formatRelativeTime = (dateStr: string) => {
  if (!dateStr) return '-'
  const diff = new Date().getTime() - new Date(dateStr).getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const formatDateTime = (dateStr: string) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
}

const extractDomain = (url: string) => { 
  if (!url) return '-'
  // 对于上传的文件，显示"本地文件"
  if (url.startsWith('file://')) return '本地文件'
  try { return new URL(url).hostname } catch { return '-' } 
}
const getSourceTypeTag = (type: string) => ({ crawler: 'success', web_search: 'warning', upload: 'primary' }[type || 'crawler'] || 'success')
const getSourceTypeLabel = (type: string) => ({ crawler: 'URL爬取', web_search: '全网检索', upload: '文件上传' }[type || 'crawler'] || 'URL爬取')

// 打开URL或下载文档
const openDocumentUrl = (doc: DocumentListItem) => { 
  if (!doc.source_url) return
  
  // 如果是上传的文件（file:// 开头），触发下载
  if (doc.source_url.startsWith('file://') || doc.source_type === 'upload') {
    // 使用 retrieval API 下载文档（不需要知识库ID）
    const downloadUrl = `/api/retrieval/documents/${doc.id}/download`
    // 直接在新窗口打开下载链接
    window.open(downloadUrl, '_blank')
  } else {
    // 普通URL，在新窗口打开
    window.open(doc.source_url, '_blank')
  }
}

const previewDocument = async (doc: DocumentListItem) => {
  previewDoc.value = doc; previewDialogVisible.value = true; loadingContent.value = true; previewContent.value = ''; previewExternalLinks.value = []; previewImages.value = []
  try {
    const response = await fetch(`/api/retrieval/documents/${doc.id}`)
    if (response.ok) { 
      const data = await response.json()
      previewContent.value = data.content || '暂无内容'
      previewExternalLinks.value = data.external_links || []
      // 从 extra_metadata 中获取图片
      if (data.extra_metadata && data.extra_metadata.images) {
        previewImages.value = data.extra_metadata.images
      }
    }
    else { previewContent.value = '加载失败' }
  } catch { previewContent.value = '加载失败' }
  finally { loadingContent.value = false }
}

const indexDocument = async (doc: DocumentListItem) => {
  try { await ElMessageBox.confirm('确定要为该文档生成索引吗？', '提示'); ElMessage.success('索引任务已提交') } catch {}
}

const deleteDocument = async (doc: DocumentListItem) => {
  try {
    await ElMessageBox.confirm(`确定要删除文档 "${doc.title}" 吗？此操作不可恢复。`, '删除确认', { type: 'warning' })
    const response = await fetch(`/api/retrieval/documents/${doc.id}`, { method: 'DELETE' })
    if (response.ok) {
      ElMessage.success('文档删除成功')
      loadDocuments()
    } else {
      ElMessage.error('删除失败')
    }
  } catch {}
}

const handleDocAction = (command: string, doc: DocumentListItem) => {
  if (command === 'view') {
    previewDocument(doc)
  } else if (command === 'delete') {
    deleteDocument(doc)
  }
}

// 开始编辑文档标题
const startEditTitle = (doc: DocumentListItem) => {
  editingDocId.value = doc.id
  editingDocTitle.value = doc.title
  nextTick(() => {
    titleInputRef.value?.focus()
  })
}

// 保存文档标题
const saveDocTitle = async (doc: DocumentListItem) => {
  if (!editingDocTitle.value.trim()) {
    ElMessage.warning('标题不能为空')
    editingDocTitle.value = doc.title
    editingDocId.value = null
    return
  }
  
  if (editingDocTitle.value === doc.title) {
    editingDocId.value = null
    return
  }
  
  try {
    // 调用API更新文档标题
    const kbId = selectedKnowledgeBase.value?.id || 'default'
    await updateDocument(kbId, doc.id, { title: editingDocTitle.value })
    doc.title = editingDocTitle.value
    ElMessage.success('标题已更新')
  } catch (error: any) {
    ElMessage.error(error.message || '更新标题失败')
    editingDocTitle.value = doc.title
  } finally {
    editingDocId.value = null
  }
}

// 取消编辑标题
const cancelEditTitle = () => {
  editingDocId.value = null
  editingDocTitle.value = ''
}

const handleBatchIndex = () => { indexDialogVisible.value = true }
const confirmBatchIndex = async () => {
  indexing.value = true
  try { const res = await batchIndex(indexForm.value.limit); ElMessage.success(res.message || '批量索引完成'); indexDialogVisible.value = false }
  catch {} finally { indexing.value = false }
}

// 监听路由变化，处理前进后退和URL跳转
watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      const targetKb = knowledgeBases.value.find(kb => kb.id === newId)
      if (targetKb) {
        selectedKnowledgeBase.value = targetKb
        loadDocuments()
      }
    } else {
      selectedKnowledgeBase.value = null
    }
  }
)

onMounted(async () => {
  // 加载系统设置
  await loadSystemSettings()
  // 加载知识库列表
  await loadKnowledgeBases()
  // 加载标签数据
  loadTagsFromStorage()
  
  // 检查路由参数，自动选择知识库
  const kbId = route.params.id as string
  if (kbId) {
    const targetKb = knowledgeBases.value.find(kb => kb.id === kbId)
    if (targetKb) {
      selectedKnowledgeBase.value = targetKb
      // 加载该知识库的文档
      await loadDocuments()
    } else {
      ElMessage.warning(`未找到ID为 "${kbId}" 的知识库`)
      // 重定向到知识库列表页
      router.replace('/knowledge')
    }
  }
  
  // 添加全局点击事件监听，点击空白区域关闭标签弹出面板
  document.addEventListener('click', handleGlobalClick)
})

// 全局点击事件处理
const handleGlobalClick = (event: MouseEvent) => {
  // 如果有打开的标签弹出面板，关闭它
  if (activeTagPopover.value) {
    activeTagPopover.value = null
  }
}

// 组件卸载时移除事件监听和清理定时器
onUnmounted(() => {
  document.removeEventListener('click', handleGlobalClick)
  stopVectorizePolling()
  stopVectorizeStatusPolling()
})
</script>


<style scoped lang="scss">
.knowledge-page {
  min-height: calc(100vh - 104px);  // 减去header和padding
  background: #f5f7fa;
  
  // 全局滚动条样式
  &::-webkit-scrollbar,
  *::-webkit-scrollbar {
    width: 12px;
    height: 12px;
  }
  &::-webkit-scrollbar-track,
  *::-webkit-scrollbar-track {
    background: #e8e8e8;
    border-radius: 6px;
  }
  &::-webkit-scrollbar-thumb,
  *::-webkit-scrollbar-thumb {
    background: #b0b0b0;
    border-radius: 6px;
    &:hover {
      background: #a8a8a8;
    }
  }
  
  // 当显示创建向导时，需要特殊处理
  &:has(.create-wizard-view) {
    margin: -20px;
    padding: 0;
    min-height: calc(100vh - 64px);  // 只减去header高度
  }
  
  // 当显示API文档视图时
  &:has(.api-doc-view) {
    margin: -20px;
    padding: 0;
    min-height: calc(100vh - 64px);
  }
}

// API 文档视图样式
.api-doc-view {
  height: calc(100vh - 64px);
  display: flex;
  flex-direction: column;
  background: white;
  
  .api-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 24px;
    border-bottom: 1px solid #e5e7eb;
    background: white;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 8px;
      
      .back-btn {
        font-size: 14px;
        color: #6b7280;
        padding: 4px 8px;
        
        &:hover {
          color: #4285f4;
        }
      }
      
      .header-divider {
        color: #d1d5db;
      }
      
      .header-title {
        font-size: 14px;
        color: #374151;
        font-weight: 500;
      }
    }
    
    .header-right {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .api-endpoint-label {
        font-size: 13px;
        color: #6b7280;
      }
      
      .api-endpoint-box {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 6px 12px;
        background: #f3f4f6;
        border-radius: 6px;
        border: 1px solid #e5e7eb;
        
        .endpoint-url {
          font-size: 13px;
          color: #374151;
          font-family: 'Monaco', 'Menlo', monospace;
        }
        
        .copy-btn {
          padding: 2px;
          color: #6b7280;
          
          &:hover {
            color: #4285f4;
          }
        }
      }
      
      .run-btn {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        background: #10b981;
        color: white;
        border: none;
        border-radius: 6px;
        font-size: 13px;
        
        &:hover {
          background: #059669;
        }
      }
    }
  }
  
  .api-main-content {
    flex: 1;
    display: flex;
    overflow: hidden;
    
    .api-doc-content {
      flex: 1;
      padding: 32px 48px;
      overflow-y: auto;
      max-width: calc(100% - 280px);
      
      .doc-title {
        font-size: 28px;
        font-weight: 600;
        color: #111827;
        margin-bottom: 32px;
      }
      
      .doc-section {
        margin-bottom: 48px;
        padding-bottom: 32px;
        border-bottom: 1px solid #e5e7eb;
        
        &:last-child {
          border-bottom: none;
        }
        
        .api-method {
          display: flex;
          align-items: center;
          gap: 12px;
          margin-bottom: 16px;
          
          .method-badge {
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            
            &.get {
              background: #dbeafe;
              color: #1d4ed8;
            }
            
            &.post {
              background: #dcfce7;
              color: #15803d;
            }
            
            &.put {
              background: #fef3c7;
              color: #b45309;
            }
            
            &.delete {
              background: #fee2e2;
              color: #dc2626;
            }
          }
          
          .api-path {
            font-size: 14px;
            color: #374151;
            font-family: 'Monaco', 'Menlo', monospace;
            background: #f3f4f6;
            padding: 4px 8px;
            border-radius: 4px;
          }
        }
        
        .section-title {
          font-size: 20px;
          font-weight: 600;
          color: #111827;
          margin-bottom: 12px;
        }
        
        .section-desc {
          font-size: 14px;
          color: #4b5563;
          line-height: 1.6;
          margin-bottom: 16px;
          
          code.inline-code {
            background: #f3f4f6;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 13px;
            color: #dc2626;
          }
        }
        
        .subsection-title {
          font-size: 16px;
          font-weight: 600;
          color: #374151;
          margin: 24px 0 12px;
        }
        
        .code-block {
          background: #1f2937;
          border-radius: 8px;
          overflow: hidden;
          margin: 16px 0;
          
          .code-header {
            padding: 10px 16px;
            background: #374151;
            color: #9ca3af;
            font-size: 12px;
            font-weight: 500;
          }
          
          .code-content {
            padding: 16px;
            margin: 0;
            overflow-x: auto;
            
            code {
              color: #e5e7eb;
              font-family: 'Monaco', 'Menlo', monospace;
              font-size: 13px;
              line-height: 1.5;
            }
          }
        }
        
        .param-table {
          border: 1px solid #e5e7eb;
          border-radius: 8px;
          overflow: hidden;
          margin: 16px 0;
          
          .param-row {
            display: grid;
            grid-template-columns: 150px 100px 1fr;
            padding: 12px 16px;
            border-bottom: 1px solid #e5e7eb;
            
            &:last-child {
              border-bottom: none;
            }
            
            &.header {
              background: #f9fafb;
              font-weight: 600;
              color: #374151;
              font-size: 13px;
            }
            
            .param-name {
              font-size: 13px;
              
              code {
                background: #f3f4f6;
                padding: 2px 6px;
                border-radius: 4px;
                font-family: 'Monaco', 'Menlo', monospace;
                color: #dc2626;
              }
            }
            
            .param-type {
              font-size: 13px;
              color: #6b7280;
            }
            
            .param-desc {
              font-size: 13px;
              color: #4b5563;
            }
          }
        }
        
        .request-example {
          background: #1f2937;
          border-radius: 8px;
          overflow: hidden;
          margin: 16px 0;
          
          .example-header {
            padding: 10px 16px;
            background: #374151;
            color: #9ca3af;
            font-size: 12px;
            font-weight: 500;
          }
          
          .code-content {
            padding: 16px;
            margin: 0;
            
            code {
              color: #e5e7eb;
              font-family: 'Monaco', 'Menlo', monospace;
              font-size: 13px;
            }
          }
        }
      }
    }
    
    .api-toc {
      width: 280px;
      border-left: 1px solid #e5e7eb;
      background: #fafafa;
      display: flex;
      flex-direction: column;
      
      .toc-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 16px 20px;
        border-bottom: 1px solid #e5e7eb;
        
        .toc-title {
          font-size: 14px;
          font-weight: 600;
          color: #374151;
        }
        
        .toc-close {
          padding: 4px;
          color: #6b7280;
          
          &:hover {
            color: #374151;
          }
        }
      }
      
      .toc-list {
        flex: 1;
        overflow-y: auto;
        padding: 12px 0;
        
        .toc-item {
          display: block;
          padding: 8px 20px;
          font-size: 13px;
          color: #4b5563;
          text-decoration: none;
          transition: all 0.2s;
          border-left: 2px solid transparent;
          
          &:hover {
            color: #4285f4;
            background: #f3f4f6;
          }
          
          &.active {
            color: #4285f4;
            background: #eff6ff;
            border-left-color: #4285f4;
            font-weight: 500;
          }
        }
      }
    }
  }
}

// 创建向导样式
.create-wizard-view {
  height: calc(100vh - 64px);  // 改为固定高度，不超出
  max-height: calc(100vh - 64px);
  display: flex;
  overflow: hidden;  // 防止内容溢出
  flex-direction: column;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);

  .wizard-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 24px;
    border-bottom: 1px solid #e0e0e0;
    background: white;

    .back-btn {
      font-size: 14px;
      color: #333;
      &:hover { color: #4285f4; }
    }

    .wizard-steps {
      display: flex;
      align-items: center;
      gap: 8px;

      .step-item {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 14px;
        color: #9aa0a6;

        .step-number {
          width: 24px;
          height: 24px;
          border-radius: 50%;
          background: #e0e0e0;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 12px;
          font-weight: 600;
        }

        &.active {
          background: #e8f0fe;
          color: #4285f4;
          .step-number { background: #4285f4; color: white; }
        }

        &.completed {
          color: #34a853;
          .step-number { background: #34a853; color: white; }
        }
      }
    }
  }

  .wizard-content {
    flex: 1;
    padding: 24px 16px;
    max-width: 100%;
    margin: 0;
    width: 100%;
    overflow: hidden;
    display: flex;
    flex-direction: column;

    .step-content {
      max-width: 800px;
      
      &.step-content-wide {
        max-width: 100%;
        display: flex;
        flex-direction: column;
        flex: 1;
        min-height: 0;
        padding: 0;
        margin: 0;
        overflow: hidden;
      }
      
      .step-title {
        font-size: 18px;
        font-weight: 600;
        color: #202124;
        margin-bottom: 20px;
      }

      .source-options {
        display: flex;
        gap: 16px;
        margin-bottom: 20px;

        .source-option {
          flex: 1;
          padding: 20px;
          border: 2px solid #e0e0e0;
          border-radius: 12px;
          cursor: pointer;
          transition: all 0.2s;
          display: flex;
          align-items: center;
          gap: 12px;

          &:hover { border-color: #4285f4; background: #f8fbff; }
          &.active { border-color: #4285f4; background: #e8f0fe; }

          .option-icon {
            width: 40px;
            height: 40px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;

            &.file-icon { background: #e8f0fe; color: #4285f4; }
            &.notion-icon { background: #f0f0f0; color: #333; }
            &.web-icon { background: #e6f4ea; color: #34a853; }
          }

          .option-label { font-size: 14px; font-weight: 500; color: #202124; }
        }
      }

      .section-title {
        font-size: 14px;
        font-weight: 500;
        color: #5f6368;
        margin-bottom: 16px;
      }

      .upload-section {
        .upload-area {
          border: 2px dashed #dadce0;
          border-radius: 12px;
          padding: 30px;
          text-align: center;
          cursor: pointer;
          transition: all 0.2s;

          &:hover { border-color: #4285f4; background: #f8fbff; }

          .upload-icon { font-size: 40px; color: #9aa0a6; margin-bottom: 12px; }
          .upload-text { font-size: 14px; color: #5f6368; margin-bottom: 8px; display: flex; align-items: center; justify-content: center; gap: 4px; }
          .upload-hint { font-size: 12px; color: #9aa0a6; line-height: 1.5; }
        }

        .uploaded-files {
          margin-top: 16px;

          .file-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 16px;
            background: #f8f9fa;
            border-radius: 8px;
            margin-bottom: 8px;

            .file-icon { font-size: 18px; color: #4285f4; }
            .file-name { flex: 1; font-size: 14px; color: #202124; }
            .file-size { font-size: 12px; color: #9aa0a6; }
          }
        }
        
        .next-step-row {
          display: flex;
          justify-content: flex-end;
          margin-top: 16px;
          
          .next-step-btn {
            background: #2563eb;
            border-color: #2563eb;
            padding: 10px 24px;
            font-size: 14px;
            border-radius: 20px;
            
            &:hover:not(:disabled) {
              background: #1d4ed8;
              border-color: #1d4ed8;
            }
            
            &:disabled {
              background: #93c5fd;
              border-color: #93c5fd;
            }
            
            .arrow-icon {
              margin-left: 4px;
            }
          }
        }
      }

      .web-section, .notion-section {
        .web-hint, .notion-hint {
          margin-top: 12px;
          font-size: 12px;
          color: #9aa0a6;
        }
      }

      .step-footer {
        margin-top: 20px;
        padding-top: 16px;
        border-top: 1px solid #e0e0e0;
      }

      // 步骤2 新版分段设置样式
      .segment-page-layout {
        display: flex;
        gap: 0;
        flex: 1;
        min-height: 0;
        height: 100%;
        overflow: hidden;
        margin: 0;
        padding: 0;
      }

      .segment-settings-panel {
        flex: 0 0 45%;
        max-width: 45%;
        padding-right: 16px;
        padding-left: 0;
        border-right: none;
        overflow-y: auto;
        overflow-x: hidden;

        // 自定义滚动条样式
        &::-webkit-scrollbar {
          width: 12px;
        }
        &::-webkit-scrollbar-track {
          background: #e8e8e8;
          border-radius: 6px;
        }
        &::-webkit-scrollbar-thumb {
          background: #b0b0b0;
          border-radius: 6px;
          &:hover {
            background: #a8a8a8;
          }
        }

        // 分段设置区块样式
        .segment-block {
          background: white;
          border: 1px solid #e8e8e8;
          border-radius: 8px;
          padding: 16px;
          margin-bottom: 12px;

          .block-title-row {
            margin-bottom: 12px;
            .block-title {
              font-size: 14px;
              font-weight: 600;
              color: #1f2329;
            }
          }

          // 模式容器 - 整体边框
          .mode-container {
            background: white;
            border: 2px solid #e5e7eb;
            border-radius: 8px;
            margin-bottom: 12px;
            cursor: pointer;
            transition: all 0.2s;

            &:hover {
              border-color: #93c5fd;
            }

            &.active {
              cursor: default;
            }

            &.general-mode.active {
              border-color: #3b82f6;
              background: #f8faff;
            }

            &.parent-child-mode.active {
              border-color: #f97316;
              background: #fffbf5;
            }

            .mode-header {
              display: flex;
              align-items: center;
              gap: 10px;
              padding: 10px 12px;
            }

            .mode-content {
              padding: 0 12px 12px 12px;
              cursor: default;
            }

            .mode-icon {
              width: 32px;
              height: 32px;
              border-radius: 6px;
              display: flex;
              align-items: center;
              justify-content: center;
              color: white;
              font-size: 16px;

              &.blue {
                background: #3b82f6;
              }

              &.orange {
                background: #f97316;
              }
            }

            .mode-info {
              display: flex;
              flex-direction: column;
              gap: 2px;

              .mode-name {
                font-size: 14px;
                font-weight: 600;
                color: #1f2329;
              }

              .mode-desc-text {
                font-size: 13px;
                color: #6b7280;
              }
            }
          }

          // 父子分段设置
          .parent-child-section {
            margin-bottom: 20px;

            &:last-child {
              margin-bottom: 0;
            }

            .section-header {
              margin-bottom: 12px;

              .section-title {
                font-size: 14px;
                font-weight: 600;
                color: #1f2329;
              }
            }

            .parent-type-options {
              display: flex;
              gap: 12px;
              margin-bottom: 16px;

              .type-option {
                flex: 1;
                padding: 12px 16px;
                background: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.2s;

                &:hover {
                  border-color: #f97316;
                }

                &.active {
                  border-color: #f97316;
                  background: #fff7ed;
                }

                .el-radio {
                  :deep(.el-radio__label) {
                    font-size: 13px;
                    color: #374151;
                  }
                }
              }
            }

            .fulltext-warning {
              display: flex;
              align-items: center;
              gap: 8px;
              padding: 12px 16px;
              background: #fef3c7;
              border: 1px solid #fcd34d;
              border-radius: 8px;
              font-size: 13px;
              color: #92400e;

              .warning-icon {
                font-size: 16px;
                color: #f59e0b;
              }
            }
          }

          // 三列输入
          .segment-inputs-row {
            display: flex;
            gap: 16px;
            margin-bottom: 12px;

            &.two-cols {
              .segment-input-item {
                flex: 1;
              }
            }

            .segment-input-item {
              flex: 1;

              .input-label {
                display: flex;
                align-items: center;
                gap: 4px;
                font-size: 14px;
                font-weight: 600;
                color: #1f2329;
                margin-bottom: 8px;

                .help-icon {
                  font-size: 14px;
                  color: #9ca3af;
                }
              }

              .el-input, .el-input-number {
                width: 100%;
              }

              .input-with-suffix {
                display: flex;
                align-items: center;
                gap: 8px;

                .el-input-number {
                  flex: 1;
                }

                .input-suffix {
                  font-size: 13px;
                  color: #6b7280;
                  white-space: nowrap;
                }
              }
            }
          }

          // 文本预处理规则
          .preprocess-section {
            margin-bottom: 8px;

            .preprocess-title {
              font-size: 14px;
              font-weight: 600;
              color: #1f2329;
              margin-bottom: 6px;
            }

            .preprocess-checkboxes {
              display: flex;
              flex-direction: column;
              gap: 6px;

              .el-checkbox {
                height: auto;
                
                :deep(.el-checkbox__label) {
                  font-size: 13px;
                  color: #374151;
                }
              }
            }
          }

          // Q&A 分段选项
          .qa-segment-option {
            display: flex;
            align-items: center;
            padding: 8px 0;
            border-top: 1px solid #e5e7eb;
            margin-top: 6px;

            .el-checkbox {
              :deep(.el-checkbox__label) {
                font-size: 13px;
                color: #6b7280;
              }
            }

            .help-icon {
              font-size: 14px;
              color: #9ca3af;
              margin-left: 8px;
            }
          }

          // 底部按钮
          .segment-actions {
            display: flex;
            align-items: center;
            gap: 12px;
            padding-top: 10px;
            border-top: 1px solid #e5e7eb;
            margin-top: 10px;

            .el-button {
              &:first-child {
                background: #eff6ff;
                border-color: #3b82f6;
                color: #3b82f6;

                &:hover {
                  background: #dbeafe;
                  border-color: #2563eb;
                  color: #2563eb;
                }

                .el-icon {
                  color: #3b82f6;
                }

                &:hover .el-icon {
                  color: #2563eb;
                }
              }
            }
          }
        }

        .settings-block {
          background: white;
          border: 1px solid #e8e8e8;
          border-radius: 8px;
          padding: 20px;
          margin-bottom: 16px;

          &.no-border {
            border: none;
            background: transparent;
            padding: 0;
          }

          // 可折叠下拉框样式覆盖 - 统一卡片样式
          &.collapsible-block {
            padding: 0;
            overflow: hidden;
            border: 1px solid #e8e8e8;
            border-radius: 8px;
            background: #fafafa;

            .block-title-row.clickable {
              cursor: pointer;
              display: flex;
              justify-content: space-between;
              align-items: center;
              padding: 12px 16px;
              margin-bottom: 0;
              background: #fafafa;
              transition: background 0.2s;

              &:hover {
                background: #f0f0f0;
                .block-title {
                  color: #4285f4;
                }
              }

              .block-title {
                font-size: 14px;
                font-weight: 600;
                color: #1f2329;
              }

              .collapse-icon {
                font-size: 12px;
                color: #8f959e;
                transition: transform 0.3s ease;

                &.expanded {
                  transform: rotate(180deg);
                }
              }
            }

            .collapsible-content {
              padding: 12px 16px;
              border-top: 1px solid #e8e8e8;
              background: white;
            }

            // 分段设置专用内容区域 - 保持原有卡片样式
            .segment-settings-content {
              padding: 12px 16px;
              border-top: 1px solid #e8e8e8;
              background: white;

              .mode-container {
                background: white;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                margin-bottom: 12px;
                cursor: pointer;
                transition: all 0.2s;

                &:last-child {
                  margin-bottom: 0;
                }

                &:hover {
                  border-color: #93c5fd;
                }

                &.active {
                  cursor: default;
                }

                &.general-mode.active {
                  border-color: #3b82f6;
                  background: #f8faff;
                }

                &.parent-child-mode.active {
                  border-color: #f97316;
                  background: #fffbf5;
                }

                .mode-header {
                  display: flex;
                  align-items: center;
                  gap: 10px;
                  padding: 10px 12px;
                }

                .mode-content {
                  padding: 0 12px 12px 12px;
                  cursor: default;
                }

                .mode-icon {
                  width: 32px;
                  height: 32px;
                  border-radius: 6px;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  color: white;
                  font-size: 16px;

                  &.blue {
                    background: #3b82f6;
                  }

                  &.orange {
                    background: #f97316;
                  }
                }

                .mode-info {
                  display: flex;
                  flex-direction: column;
                  gap: 2px;

                  .mode-name {
                    font-size: 14px;
                    font-weight: 600;
                    color: #1f2329;
                  }

                  .mode-desc-text {
                    font-size: 12px;
                    color: #8f959e;
                  }
                }

                // 三列输入
                .segment-inputs-row {
                  display: flex;
                  gap: 16px;
                  margin-bottom: 12px;

                  &.two-cols {
                    .segment-input-item {
                      flex: 1;
                    }
                  }

                  .segment-input-item {
                    flex: 1;

                    .input-label {
                      display: flex;
                      align-items: center;
                      gap: 4px;
                      font-size: 14px;
                      font-weight: 600;
                      color: #1f2329;
                      margin-bottom: 6px;

                      .help-icon {
                        font-size: 14px;
                        color: #9ca3af;
                        cursor: help;
                      }
                    }

                    .input-with-suffix {
                      display: flex;
                      align-items: center;
                      gap: 8px;

                      .el-input-number {
                        flex: 1;
                      }

                      .input-suffix {
                        font-size: 13px;
                        color: #6b7280;
                        white-space: nowrap;
                      }
                    }
                  }
                }

                // 文本预处理规则
                .preprocess-section {
                  margin-bottom: 8px;

                  .preprocess-title {
                    font-size: 14px;
                    font-weight: 600;
                    color: #1f2329;
                    margin-bottom: 6px;
                  }

                  .preprocess-checkboxes {
                    display: flex;
                    flex-wrap: wrap;
                    gap: 12px;

                    .el-checkbox {
                      margin-right: 0;

                      :deep(.el-checkbox__label) {
                        font-size: 13px;
                        color: #374151;
                      }
                    }
                  }
                }

                // Q&A 分段选项
                .qa-segment-option {
                  display: flex;
                  align-items: center;
                  margin-bottom: 8px;

                  .el-checkbox {
                    margin-right: 0;

                    :deep(.el-checkbox__label) {
                      font-size: 13px;
                      color: #374151;
                    }
                  }

                  .help-icon {
                    font-size: 14px;
                    color: #9ca3af;
                    margin-left: 8px;
                    cursor: help;
                  }
                }

                // 底部按钮
                .segment-actions {
                  display: flex;
                  align-items: center;
                  gap: 12px;
                }

                // 父子分段设置
                .parent-child-section {
                  margin-bottom: 10px;

                  &:last-child {
                    margin-bottom: 0;
                  }

                  .section-header {
                    margin-bottom: 6px;

                    .section-title {
                      font-size: 14px;
                      font-weight: 600;
                      color: #1f2329;
                    }
                  }

                  .parent-type-options {
                    display: flex;
                    gap: 12px;
                    margin-bottom: 12px;

                    .type-option {
                      flex: 1;
                      padding: 12px 16px;
                      background: white;
                      border: 1px solid #e5e7eb;
                      border-radius: 8px;
                      cursor: pointer;
                      transition: all 0.2s;

                      &:hover {
                        border-color: #f97316;
                      }

                      &.active {
                        border-color: #f97316;
                        background: #fff7ed;
                      }
                    }
                  }

                  .fulltext-warning {
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    padding: 12px 16px;
                    background: #fef3c7;
                    border: 1px solid #fcd34d;
                    border-radius: 8px;
                    font-size: 13px;
                    color: #92400e;

                    .warning-icon {
                      font-size: 16px;
                      color: #f59e0b;
                    }
                  }
                }
              }
            }
          }

          .block-title-row {
            margin-bottom: 16px;
            .block-title {
              font-size: 14px;
              font-weight: 600;
              color: #1f2329;
            }
          }

          .block-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;

            .block-icon { font-size: 16px; }
            .block-title { font-size: 14px; font-weight: 600; color: #1f2329; }
          }

          .block-desc {
            font-size: 13px;
            color: #8f959e;
            margin: 0 0 16px 0;
            line-height: 1.5;
          }

          .settings-row {
            display: flex;
            gap: 16px;
            &.three-cols .setting-item { flex: 1; }
          }

          .setting-item {
            .setting-label {
              display: block;
              font-size: 13px;
              color: #1f2329;
              margin-bottom: 8px;
            }
            .input-with-unit {
              display: flex;
              align-items: center;
              gap: 8px;
              .el-input-number { flex: 1; }
              .unit { font-size: 12px; color: #8f959e; white-space: nowrap; }
            }
          }

          .preprocess-options {
            display: flex;
            flex-direction: column;
            gap: 12px;
            margin-bottom: 12px;
            .checkbox-label { font-size: 13px; color: #1f2329; }
          }

          .rule-tags {
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
            .rule-tag {
              background: #f0f0f0;
              padding: 4px 12px;
              border-radius: 4px;
              font-size: 12px;
              color: #5f6368;
            }
          }

          .index-mode-cards {
            display: flex;
            gap: 12px;
            margin-bottom: 16px;

            .mode-card {
              flex: 1;
              border: 2px solid #e8e8e8;
              border-radius: 8px;
              padding: 16px;
              cursor: pointer;
              transition: all 0.2s;
              background: white;

              &:hover:not(.disabled) {
                border-color: #d0d0d0;
              }

              &.active {
                border-color: #4285f4;
                background: #f0f7ff;
              }

              &.disabled {
                cursor: not-allowed;
                opacity: 0.6;
                background: #f5f5f5;
              }

              .card-header {
                display: flex;
                align-items: center;
                gap: 12px;
                margin-bottom: 12px;

                .card-icon {
                  width: 32px;
                  height: 32px;
                  border-radius: 50%;
                  display: flex;
                  align-items: center;
                  justify-content: center;
                  color: white;
                  font-size: 16px;

                  &.orange {
                    background: #ff9500;
                  }

                  &.blue {
                    background: #4285f4;
                  }
                }

                .card-title-section {
                  display: flex;
                  align-items: center;
                  gap: 8px;

                  .card-title {
                    font-size: 14px;
                    font-weight: 600;
                    color: #1f2329;
                  }
                }

                .card-title {
                  font-size: 14px;
                  font-weight: 600;
                  color: #1f2329;
                }
              }

              .card-desc {
                font-size: 13px;
                color: #8f959e;
                line-height: 1.5;
              }
            }
          }

          .warning-box {
            display: flex;
            align-items: flex-start;
            gap: 12px;
            background: #fff7e6;
            border: 1px solid #ffd666;
            border-radius: 6px;
            padding: 12px 16px;
            margin-bottom: 16px;
            font-size: 13px;
            color: #8f6000;

            .warning-icon {
              flex-shrink: 0;
              font-size: 16px;
              color: #ff9500;
              margin-top: 2px;
            }
          }

          /* 检索设置内容区域 - 与召回测试保持一致 */
          .retrieval-settings-content {
            .retrieval-header-row {
              display: flex;
              align-items: center;
              margin-bottom: 12px;
              
              .retrieval-header-title {
                font-size: 16px;
                font-weight: 600;
                color: #1f2329;
              }
              
              .retrieval-header-link {
                font-size: 12px;
                color: #409eff;
                margin-left: 12px;
                cursor: pointer;
              }
            }
          }

          /* 检索选项卡片 - 与召回测试保持一致 */
          .retrieval-option-card {
            padding: 10px 14px;
            border: 1px solid #e4e7ed;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
            margin-bottom: 8px;
            
            &:hover {
              border-color: #c0c4cc;
            }
            
            &.active {
              border-color: #409eff;
              background: #fafbfc;
            }
            
            .option-header {
              display: flex;
              align-items: center;
              gap: 8px;
              margin-bottom: 6px;
            }
            
            .option-icon {
              width: 28px;
              height: 28px;
              border-radius: 6px;
              display: flex;
              align-items: center;
              justify-content: center;
              font-size: 16px;
              
              &.purple {
                background: #f3e8ff;
                color: #9333ea;
              }
              
              &.blue {
                background: #e0f2fe;
                color: #0284c7;
              }
              
              &.green {
                background: #dcfce7;
                color: #16a34a;
              }
            }
            
            .option-title {
              font-size: 14px;
              font-weight: 500;
              color: #303133;
            }
            
            .option-desc {
              font-size: 12px;
              color: #909399;
              line-height: 1.4;
            }
            
            .recommend-tag {
              margin-left: 8px;
              font-size: 11px;
            }
            
            .option-detail {
              margin-top: 10px;
              padding-top: 10px;
              border-top: 1px solid #e4e7ed;
            }
            
            .rerank-row {
              display: flex;
              align-items: center;
              gap: 8px;
              margin-bottom: 8px;
            }
            
            .rerank-label {
              font-size: 14px;
              color: #303133;
            }
            
            .rerank-model-row {
              margin-bottom: 10px;
            }
            
            .params-row {
              display: flex;
              flex-direction: column;
              gap: 10px;
            }
            
            .param-item {
              display: flex;
              flex-direction: column;
              gap: 6px;
            }
            
            .param-label {
              font-size: 13px;
              color: #606266;
              display: flex;
              align-items: center;
              gap: 4px;
            }
            
            .param-label-row {
              display: flex;
              align-items: center;
              gap: 2px;
              
              .el-checkbox {
                margin-right: 0;
              }
              
              .el-checkbox :deep(.el-checkbox__label) {
                display: none;
              }
            }
            
            .param-input-row {
              display: flex;
              align-items: center;
            }
            
            .help-icon {
              font-size: 14px;
              color: #9ca3af;
            }
          }
          
          /* 混合检索模式选择器 */
          .hybrid-mode-selector {
            display: flex;
            gap: 10px;
            margin-bottom: 10px;
          }
          
          .hybrid-mode-card {
            flex: 1;
            display: flex;
            align-items: flex-start;
            gap: 8px;
            padding: 10px;
            border: 1px solid #e4e7ed;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;
            
            &:hover {
              border-color: #c0c4cc;
            }
            
            &.active {
              border-color: #409eff;
              background: #f0f9ff;
            }
            
            .hybrid-mode-icon {
              width: 28px;
              height: 28px;
              border-radius: 6px;
              display: flex;
              align-items: center;
              justify-content: center;
              flex-shrink: 0;
              
              &.blue {
                background: #e0f2fe;
                color: #0284c7;
              }
              
              &.purple {
                background: #f3e8ff;
                color: #9333ea;
              }
            }
            
            .hybrid-mode-content {
              flex: 1;
              
              .hybrid-mode-title {
                font-size: 13px;
                font-weight: 500;
                color: #303133;
                margin-bottom: 4px;
              }
              
              .hybrid-mode-desc {
                font-size: 12px;
                color: #909399;
                line-height: 1.4;
              }
            }
            
            .hybrid-mode-radio {
              margin-left: auto;
              
              :deep(.el-radio__label) {
                display: none;
              }
            }
          }
          
          /* 权重滑块区域 */
          .weight-slider-section {
            margin-bottom: 10px;
            
            .weight-labels {
              display: flex;
              justify-content: space-between;
              margin-top: 4px;
              
              .weight-label {
                font-size: 12px;
                
                &.semantic {
                  color: #409eff;
                }
                
                &.keyword {
                  color: #67c23a;
                }
              }
            }
          }
        }
      }

      .segment-preview-panel {
        flex: 1;
        background: white;
        border: none;
        border-left: 1px solid #e5e7eb;
        border-radius: 0;
        padding: 20px;
        padding-left: 24px;
        padding-right: 0;
        display: flex;
        flex-direction: column;
        overflow: hidden;
        height: 100%;
        min-height: 0;

        .settings-block {
          margin-bottom: 16px;
          
          &.collapsible-block {
            border: 1px solid #e8e8e8;
            border-radius: 8px;
            padding: 12px 16px;
            background: #fafafa;
          }
          
          .block-title-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            
            &.clickable {
              cursor: pointer;
              
              &:hover {
                .block-title {
                  color: #4285f4;
                }
              }
            }
            
            .block-title {
              font-size: 14px;
              font-weight: 600;
              color: #1f2329;
            }
            
            .collapse-icon {
              color: #8f959e;
              transition: transform 0.3s;
              
              &.expanded {
                transform: rotate(180deg);
              }
            }
          }
          
          .collapsible-content {
            margin-top: 12px;
            
            .preview-file-row {
              display: flex;
              flex-direction: column;
              gap: 8px;
              
              .preview-file-select {
                :deep(.el-input__wrapper) {
                  background: white;
                  border: 1px solid #e8e8e8;
                  border-radius: 6px;
                  
                  &:hover {
                    border-color: #d0d0d0;
                  }
                  
                  &.is-focus {
                    border-color: #4285f4;
                  }
                }
              }
              
              .file-count-text {
                font-size: 12px;
                color: #8f959e;
              }
            }
            
            .no-file-hint {
              font-size: 13px;
              color: #8f959e;
            }
          }
        }

        .preview-header-row {
          display: flex;
          align-items: center;
          gap: 16px;
          margin-bottom: 16px;
          padding-bottom: 16px;
          border-bottom: 1px solid #e8e8e8;
          flex-shrink: 0;
          .preview-title { font-size: 14px; font-weight: 600; color: #1f2329; }
          .file-count { font-size: 12px; color: #8f959e; margin-left: auto; }
          
          .preview-file-select {
            :deep(.el-input__wrapper) {
              background: #fafafa;
              border: 1px solid #e8e8e8;
              border-radius: 8px;
              
              &:hover {
                border-color: #d0d0d0;
              }
              
              &.is-focus {
                border-color: #4285f4;
              }
            }
          }
        }

        .preview-content-box {
          flex: 1;
          overflow-y: auto;
          min-height: 0;

          // 自定义滚动条样式 - 与左侧保持一致
          &::-webkit-scrollbar {
            width: 12px;
          }
          &::-webkit-scrollbar-track {
            background: #e8e8e8;
            border-radius: 6px;
          }
          &::-webkit-scrollbar-thumb {
            background: #b0b0b0;
            border-radius: 6px;
            &:hover {
              background: #a8a8a8;
            }
          }

          .preview-loading-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 300px;
            color: #8f959e;
            .is-loading { font-size: 32px; margin-bottom: 12px; color: #4285f4; }
          }

          .preview-empty-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 300px;
            color: #8f959e;
            .empty-icon { font-size: 48px; margin-bottom: 12px; color: #d0d0d0; }
            p { font-size: 14px; margin: 0; }
          }

          .preview-pdf-notice {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 300px;
            color: #8f959e;
            background: #fef7e0;
            border: 1px dashed #f0c14b;
            border-radius: 8px;
            margin: 16px;
            
            .pdf-icon { 
              font-size: 48px; 
              margin-bottom: 16px; 
              color: #e74c3c; 
            }
            .pdf-title { 
              font-size: 16px; 
              font-weight: 600;
              color: #333;
              margin: 0 0 8px 0; 
            }
            .pdf-desc { 
              font-size: 14px; 
              color: #666;
              margin: 0 0 4px 0; 
            }
            .pdf-hint { 
              font-size: 12px; 
              color: #999;
              margin: 0; 
            }
          }

          .preview-segments-list {
            .preview-segment-item {
              background: #f8f9fa;
              border: 1px solid #e8e8e8;
              border-radius: 8px;
              padding: 12px;
              margin-bottom: 12px;
              &:last-child { margin-bottom: 0; }

              .segment-item-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 8px;
                .segment-num { font-size: 12px; font-weight: 600; color: #4285f4; background: #e8f0fe; padding: 2px 8px; border-radius: 4px; }
                .segment-len { font-size: 12px; color: #8f959e; }
              }

              .segment-item-title {
                font-size: 14px;
                font-weight: 600;
                color: #1a1a1a;
                margin-bottom: 8px;
                padding-bottom: 6px;
                border-bottom: 1px dashed #e8e8e8;
              }

              .segment-item-content {
                font-size: 13px;
                color: #5f6368;
                line-height: 1.6;
                max-height: 120px;
                overflow: hidden;
                text-overflow: ellipsis;
                display: -webkit-box;
                -webkit-line-clamp: 5;
                -webkit-box-orient: vertical;
              }
            }
          }
        }
      }

      .segment-footer {
        margin-top: 0;
        padding: 12px 0;
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 16px;
        flex-shrink: 0;

        :deep(.el-button.prev-btn) {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          border: 1px solid #d9d9d9 !important;
          background: #f5f5f5 !important;
          color: #666666 !important;
          padding: 8px 16px !important;
          border-radius: 8px !important;
          font-size: 14px !important;
          font-weight: 400 !important;
          height: auto !important;

          .el-icon {
            color: #666666 !important;
            font-size: 14px !important;
          }

          &:hover, &:focus {
            background: #e8e8e8 !important;
            border-color: #c0c0c0 !important;
            color: #555555 !important;
            
            .el-icon {
              color: #555555 !important;
            }
          }
        }

        :deep(.el-button.save-btn) {
          background: #2563eb !important;
          border-color: #2563eb !important;
          color: white !important;
          padding: 8px 20px !important;
          border-radius: 8px !important;
          font-size: 14px !important;
          font-weight: 500 !important;
          height: auto !important;

          &:hover, &:focus {
            background: #1d4ed8 !important;
            border-color: #1d4ed8 !important;
          }
        }
      }

      // 第三步处理页面样式
      &.step-content-process {
        max-width: 100%;
        padding: 0;
      }

      .process-page-layout {
        display: flex;
        gap: 32px;
        padding: 24px;
        min-height: calc(100vh - 200px);
      }

      .process-main-content {
        flex: 1;
        max-width: 700px;
      }

      .process-header {
        display: flex;
        align-items: flex-start;
        gap: 16px;
        margin-bottom: 32px;

        .header-icon {
          .rocket-icon {
            font-size: 32px;
          }
        }

        .header-text {
          .process-title {
            font-size: 24px;
            font-weight: 600;
            color: #1f2329;
            margin: 0 0 8px 0;
          }
          .process-subtitle {
            font-size: 14px;
            color: #8f959e;
            margin: 0;
          }
        }
      }

      .kb-name-section {
        margin-bottom: 24px;

        .section-label {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 14px;
          font-weight: 500;
          color: #1f2329;
          margin-bottom: 8px;

          .label-icon {
            color: #4285f4;
          }
        }

        .kb-name-input {
          :deep(.el-input__wrapper) {
            background: #f5f7fa;
            border: 1px solid #e8e8e8;
            border-radius: 8px;
            padding: 8px 12px;

            &:hover {
              border-color: #d0d0d0;
            }

            &.is-focus {
              border-color: #4285f4;
              background: white;
            }
          }
        }
      }

      .embedding-section {
        margin-bottom: 24px;

        .section-header {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 14px;
          font-weight: 500;
          color: #1f2329;
          margin-bottom: 12px;

          .loading-icon {
            color: #4285f4;
          }

          .check-icon {
            color: #34a853;
          }
        }

        .vectorize-status-message {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 10px 14px;
          background: #f6ffed;
          border: 1px solid #b7eb8f;
          border-radius: 6px;
          margin-bottom: 12px;
          font-size: 13px;
          color: #52c41a;

          .el-icon {
            font-size: 16px;
          }

          .success-icon {
            color: #52c41a;
          }

          &.error {
            background: #fff2f0;
            border-color: #ffccc7;
            color: #ff4d4f;
          }

          &.success {
            background: #f6ffed;
            border-color: #b7eb8f;
            color: #52c41a;
          }
        }

        .file-process-list {
          background: #fafafa;
          border-radius: 8px;
          padding: 12px;

          .file-process-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px;
            background: white;
            border-radius: 6px;
            margin-bottom: 8px;
            border: 1px solid #e8e8e8;

            &:last-child {
              margin-bottom: 0;
            }

            &.completed {
              border-color: #34a853;
              background: #f6fff6;
            }

            .file-info {
              display: flex;
              align-items: center;
              gap: 12px;

              .file-type-icon {
                font-size: 20px;
                color: #e74c3c;

                &.pdf-icon { color: #e74c3c; }
                &.word-icon { color: #2b579a; }
                &.excel-icon { color: #217346; }
                &.text-icon { color: #5f6368; }
              }

              .file-name {
                font-size: 14px;
                color: #1f2329;
                max-width: 300px;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
              }
            }

            .file-progress {
              min-width: 120px;
              display: flex;
              align-items: center;
              justify-content: flex-end;

              .completed-icon {
                font-size: 20px;
                color: #34a853;
              }
              
              // 进度条平滑过渡动画
              :deep(.el-progress) {
                width: 100%;
                
                .el-progress-bar__outer {
                  background-color: #e8e8e8;
                }
                
                .el-progress-bar__inner {
                  transition: width 0.3s ease-out;
                }
                
                .el-progress__text {
                  font-size: 12px !important;
                  min-width: 40px;
                }
              }
            }
          }
        }
      }

      .process-stats {
        background: #fafafa;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 24px;

        .stat-row {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 8px 0;
          border-bottom: 1px solid #e8e8e8;

          &:last-child {
            border-bottom: none;
          }

          .stat-label {
            font-size: 14px;
            color: #8f959e;
          }

          .stat-value {
            font-size: 14px;
            color: #1f2329;

            .index-badge {
              display: inline-flex;
              align-items: center;
              gap: 4px;
              padding: 2px 8px;
              border-radius: 4px;
              font-size: 12px;

              &.quality {
                background: #fff7e6;
                color: #fa8c16;
              }

              &.economy {
                background: #e6f7ff;
                color: #1890ff;
              }
            }

            .retrieval-badge {
              display: inline-flex;
              align-items: center;
              gap: 4px;
              padding: 2px 8px;
              border-radius: 4px;
              font-size: 12px;
              background: #f0f5ff;
              color: #597ef7;
            }
          }
        }
      }

      .process-actions {
        display: flex;
        align-items: center;
        gap: 12px;

        .api-btn {
          border: 1px solid #e8e8e8;
          background: white;
          color: #1f2329;

          &:hover {
            border-color: #4285f4;
            color: #4285f4;
          }
        }

        .goto-btn {
          background: #4285f4;
          border-color: #4285f4;

          &:hover {
            background: #3367d6;
            border-color: #3367d6;
          }
        }
      }

      .process-sidebar {
        width: 300px;
        flex-shrink: 0;

        .sidebar-card {
          background: #fafafa;
          border-radius: 12px;
          padding: 24px;
          border: 1px solid #e8e8e8;

          .card-icon {
            width: 40px;
            height: 40px;
            background: #e6f7ff;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 16px;

            .el-icon {
              font-size: 20px;
              color: #4285f4;
            }
          }

          .card-title {
            font-size: 16px;
            font-weight: 600;
            color: #1f2329;
            margin: 0 0 12px 0;
          }

          .card-desc {
            font-size: 14px;
            color: #8f959e;
            line-height: 1.6;
            margin: 0;
          }
        }
      }

      .process-result {
        text-align: center;
        padding: 60px 0;

        .success-icon { font-size: 64px; color: #34a853; margin-bottom: 24px; }
        h3 { font-size: 24px; font-weight: 600; color: #202124; margin-bottom: 8px; }
        p { font-size: 14px; color: #5f6368; margin-bottom: 32px; }

        .result-stats {
          display: flex;
          justify-content: center;
          gap: 48px;

          .stat-item {
            .stat-value { font-size: 32px; font-weight: 700; color: #4285f4; }
            .stat-label { font-size: 14px; color: #5f6368; margin-top: 4px; }
          }
        }
      }
    }
  }

  .wizard-footer {
    padding: 12px 24px;
    border-top: 1px solid #e0e0e0;
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    background: white;
    border-radius: 0 0 8px 8px;
  }
}

// 知识库列表视图样式
.knowledge-list-view {
  padding: 24px 32px;

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32px;

    .header-left {
      .page-title { font-size: 28px; font-weight: 600; color: #202124; margin: 0 0 4px 0; }
      .page-subtitle { font-size: 14px; color: #5f6368; }
    }
  }

  .knowledge-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
  }

  // 知识库列表分页样式
  .kb-pagination-wrapper {
    display: flex;
    justify-content: center;
    padding: 24px 0;
    margin-top: 16px;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }

  // 拖拽容器样式 - 使用 display: contents 让子元素直接参与父级 grid 布局
  .kb-draggable-container {
    display: contents;
  }

  // 拖拽时的幽灵元素样式（占位符）
  .kb-ghost {
    opacity: 0.4;
    background: #e8f0fe !important;
    border: 2px dashed #4285f4 !important;
    border-radius: 12px;
  }

  // 正在拖拽的元素样式
  .kb-drag {
    opacity: 0.95;
    transform: rotate(2deg) scale(1.02);
    box-shadow: 0 16px 40px rgba(66, 133, 244, 0.35) !important;
    z-index: 1000;
  }

  .knowledge-card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    padding-bottom: 48px;
    cursor: pointer;
    transition: all 0.3s ease;
    border: 1px solid #e0e0e0;
    position: relative;
    min-height: 220px;
    cursor: grab;

    &:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12); border-color: #4285f4; }
    
    &:active {
      cursor: grabbing;
    }

    &.create-card {
      border: 2px dashed #dadce0;
      background: #fafafa;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 200px;

      &:hover { border-color: #4285f4; background: #f0f7ff; }
      .create-icon { width: 56px; height: 56px; background: #e8f0fe; color: #4285f4; font-size: 28px; }
      .card-title { margin-top: 16px; color: #4285f4; }
      .card-desc { text-align: center; color: #9aa0a6; }
    }

    .card-icon {
      width: 48px; height: 48px; border-radius: 12px;
      display: flex; align-items: center; justify-content: center;
      color: white; font-size: 24px; margin-bottom: 16px;
    }

    .card-title { font-size: 18px; font-weight: 600; color: #202124; margin-bottom: 8px; }
    .card-stats { display: flex; align-items: center; font-size: 13px; color: #5f6368; margin-bottom: 12px; .stat-divider { margin: 0 8px; } }
    .card-desc { font-size: 14px; color: #5f6368; line-height: 1.5; margin-bottom: 16px; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
    
    // 标签区域样式 - 无标签时默认隐藏，悬停时显示
    .card-tags-section {
      display: flex;
      align-items: center;
      padding: 8px 0;
      margin-bottom: 8px;
      opacity: 0;
      transition: opacity 0.2s;
      
      &.has-tags {
        opacity: 1;
      }
      
      .tag-trigger {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 6px 10px;
        background: #f5f5f5;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.2s;
        
        &:hover {
          background: #e8f0fe;
        }
        
        .tag-icon {
          font-size: 14px;
          color: #8f959e;
        }
        
        .tag-placeholder {
          font-size: 13px;
          color: #8f959e;
        }
        
        .tag-name {
          font-size: 13px;
          color: #1f2329;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
    
    // 向量化状态显示（内联在footer中）
    .vectorize-status {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 2px 8px;
      border-radius: 4px;
      font-size: 12px;
      
      .status-icon {
        font-size: 12px;
        
        &.is-loading {
          animation: rotate 1s linear infinite;
        }
        
        &.success {
          color: #52c41a;
        }
        
        &.warning {
          color: #faad14;
        }
        
        &.pending {
          color: #8f959e;
        }
      }
      
      .status-text {
        color: #606266;
      }
      
      &.processing {
        background: #e6f7ff;
        
        .status-icon {
          color: #1890ff;
        }
        
        .status-text {
          color: #1890ff;
        }
      }
      
      &.success {
        background: #f6ffed;
        
        .status-text {
          color: #52c41a;
        }
      }
      
      &.warning {
        background: #fffbe6;
        
        .status-text {
          color: #faad14;
        }
      }
      
      &.pending {
        background: #f5f5f5;
      }
    }
    
    @keyframes rotate {
      from {
        transform: rotate(0deg);
      }
      to {
        transform: rotate(360deg);
      }
    }
    
    // 三点菜单 - 固定在卡片右下角
    .card-more-dropdown {
      position: absolute;
      bottom: 16px;
      right: 24px;
      
      .more-btn {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 28px;
        height: 28px;
        border-radius: 6px;
        cursor: pointer;
        color: #8f959e;
        transition: all 0.2s;
        
        &:hover {
          color: #4285f4;
          background: #e8f0fe;
        }
        
        .el-icon {
          font-size: 16px;
        }
      }
    }
    
    // 悬停时显示标签区域
    &:hover {
      .card-tags-section {
        opacity: 1;
      }
    }
    
    // 更新时间和向量化状态（固定在卡片底部）
    .card-footer { 
      position: absolute;
      bottom: 16px;
      left: 24px;
      right: 60px;
      padding: 0;
      border-top: none;
      display: flex;
      align-items: center;
      justify-content: space-between;
      
      .update-time { 
        font-size: 12px; 
        color: #9aa0a6;
      } 
    }
  }
}

// 删除文字样式
.delete-text {
  color: #f56c6c;
  display: flex;
  align-items: center;
  gap: 4px;
}

// 知识库详情视图样式
.knowledge-detail-view {
  padding: 20px;

  .header-card {
    margin-bottom: 20px;
    .header-actions { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;
      .title-section { display: flex; align-items: center; gap: 12px;
        .back-btn { font-size: 14px; color: #5f6368; &:hover { color: #4285f4; } }
        .kb-icon { width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 18px; }
        .page-title { font-size: 20px; font-weight: 600; color: #202124; }
      }
      .action-buttons { display: flex; gap: 12px; }
    }
    .filters { display: flex; gap: 12px; align-items: center; }
  }

  .table-card {
    .excel-table-wrapper { overflow-x: auto; background: white;
      .excel-table { width: 100%; min-width: 1100px; border-collapse: collapse; font-size: 14px; table-layout: fixed;
        thead { position: sticky; top: 0; z-index: 10; background: #f8f9fa;
          th { padding: 14px 12px; text-align: left; font-weight: 600; color: #5f6368; border: 1px solid #dadce0; white-space: nowrap;
            &.col-title { width: 220px; }
            &.col-url { width: 220px; }
            &.col-site { width: 120px; }
            &.col-publish { width: 130px; }
            &.col-time { width: 130px; }
            &.col-source { width: 80px; text-align: center; }
            &.col-status { width: 80px; text-align: center; }
            &.col-actions { width: 120px; text-align: center; }
          }
        }
        tbody {
          .data-row { transition: background 0.2s; &:hover { background: #f8f9fa; }
            td { padding: 12px; border: 1px solid #dadce0; vertical-align: middle; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
              &.col-title {
                .title-cell { display: flex; align-items: center; gap: 8px;
                  .title-text { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #202124; }
                  .edit-icon-wrapper { 
                    opacity: 0; 
                    display: flex; 
                    align-items: center; 
                    justify-content: center;
                    width: 28px; 
                    height: 28px; 
                    border-radius: 6px; 
                    background: #e8eaed; 
                    cursor: pointer; 
                    flex-shrink: 0; 
                    transition: opacity 0.2s, background 0.2s;
                    &:hover { background: #d3d5d9; }
                    .edit-icon { font-size: 14px; color: #5f6368; }
                  }
                }
                &:hover .edit-icon-wrapper { opacity: 1; }
              }
              &.col-url { cursor: pointer; &:hover { background-color: #e8f4fd; } .url-text { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #1a73e8; font-size: 13px; } }
              &.col-site .site-text, &.col-time .time-text, &.col-publish .time-text { color: #5f6368; font-size: 13px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: block; }
              &.col-source { width: 80px; text-align: center;
                .el-tag { border: none !important; font-size: 12px; padding: 0 8px; height: 22px; line-height: 22px; box-shadow: none !important; }
                .el-tag--success { background-color: #f6ffed !important; color: #52c41a !important; }
                .el-tag--warning { background-color: #fffbe6 !important; color: #faad14 !important; }
                .el-tag--primary { background-color: #e6f7ff !important; color: #1890ff !important; }
              }
              &.col-status { text-align: center;
                .status-indicator { display: inline-flex; align-items: center; gap: 6px;
                  .status-dot { width: 8px; height: 8px; border-radius: 50%; }
                  &.available .status-dot { background-color: #00b578; }
                  &.available .status-text { color: #00b578; font-size: 13px; }
                  &.unavailable .status-dot { background-color: #ff4d4f; }
                  &.unavailable .status-text { color: #ff4d4f; font-size: 13px; }
                }
              }
              &.col-actions { text-align: center;
                .action-buttons-row { display: flex; justify-content: center; align-items: center; gap: 12px; }
                .action-divider { width: 1px; height: 20px; background-color: #dcdfe6; }
                .action-icon-btn { padding: 4px; color: #409eff !important; background: transparent !important;
                  &:hover { color: #66b1ff !important; background-color: transparent !important; }
                  &:focus { background-color: transparent !important; }
                  .el-icon { font-size: 18px; color: #409eff !important; }
                }
                .el-button.is-text { color: #409eff !important; background: transparent !important;
                  &:hover, &:focus, &:active { color: #66b1ff !important; background: transparent !important; }
                }
              }
            }
          }
          .loading-cell, .empty-cell { padding: 60px 20px; text-align: center; border: 1px solid #dadce0;
            .is-loading { font-size: 32px; color: #4285f4; margin-right: 12px; }
            span { font-size: 16px; color: #9aa0a6; }
          }
        }
      }
    }
    
    .pagination-wrapper {
      padding: 16px 24px;
      display: flex;
      justify-content: flex-end;
      border-top: 1px solid #e0e0e0;
      
      :deep(.el-pagination) {
        flex-wrap: wrap;
        gap: 8px;
      }
    }
  }
}

.preview-content {
  .doc-info { background: #f8f9fa; padding: 16px; border-radius: 8px;
    .info-item { margin-bottom: 12px; display: flex; align-items: center; &:last-child { margin-bottom: 0; }
      .label { font-weight: 600; color: #5f6368; min-width: 100px; }
    }
  }
  .doc-content {
    h3 { font-size: 16px; font-weight: 600; color: #202124; margin-bottom: 16px; }
    .loading-content { display: flex; align-items: center; justify-content: center; padding: 40px; color: #9aa0a6; .is-loading { font-size: 24px; margin-right: 12px; } }
    .content-text { background: #fff; border: 1px solid #dadce0; border-radius: 8px; padding: 20px; max-height: 500px; overflow-y: auto; line-height: 1.8; white-space: pre-wrap; }
  }
  .images-section {
    h3 { font-size: 16px; font-weight: 600; color: #202124; margin-bottom: 16px; }
    .images-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 16px;
      .preview-image {
        width: 100%;
        height: 200px;
        border-radius: 8px;
        cursor: pointer;
        transition: transform 0.2s;
        object-fit: cover;
        &:hover { transform: scale(1.05); }
      }
      .image-error {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 200px;
        color: #9aa0a6;
        background: #f8f9fa;
        border-radius: 8px;
        .el-icon { font-size: 32px; margin-bottom: 8px; }
      }
    }
  }
  .external-links-section {
    h3 { font-size: 16px; font-weight: 600; color: #202124; margin-bottom: 16px; }
    .external-links-list {
      background: #fff; border: 1px solid #dadce0; border-radius: 8px; padding: 12px; max-height: 300px; overflow-y: auto;
      .external-link-item {
        display: flex; align-items: center; gap: 8px; padding: 8px 12px; border-bottom: 1px solid #f0f0f0;
        &:last-child { border-bottom: none; }
        .el-icon { color: #5f6368; flex-shrink: 0; }
        .link-url { word-break: break-all; font-size: 13px; }
      }
    }
  }
}

// 标签弹出面板样式
.tag-panel {
  .tag-search {
    padding: 8px;
    background: #f5f5f5;
    border-radius: 6px;
    margin-bottom: 8px;
    
    :deep(.el-input__wrapper) {
      background: transparent;
      box-shadow: none;
    }
    
    :deep(.el-input__inner) {
      font-size: 13px;
    }
  }
  
  .tag-list {
    max-height: 200px;
    overflow-y: auto;
    
    .tag-item {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 12px;
      cursor: pointer;
      border-radius: 4px;
      transition: background 0.2s;
      
      &:hover {
        background: #f5f5f5;
      }
      
      .tag-item-name {
        font-size: 13px;
        color: #1f2329;
      }
      
      :deep(.el-checkbox) {
        margin-right: 0;
      }
    }
  }
  
  .tag-empty {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 24px;
    color: #8f959e;
    
    .el-icon {
      font-size: 32px;
      margin-bottom: 8px;
    }
    
    span {
      font-size: 13px;
    }
  }
  
  .tag-footer {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 10px 12px;
    border-top: 1px solid #e8e8e8;
    margin-top: 8px;
    cursor: pointer;
    color: #8f959e;
    font-size: 13px;
    transition: all 0.2s;
    
    &:hover {
      color: #4285f4;
      background: #f5f5f5;
    }
    
    .el-icon {
      font-size: 14px;
    }
  }
}

// 管理标签对话框样式
.manage-tags-content {
  .create-tag-row {
    display: flex;
    gap: 8px;
    margin-bottom: 16px;
    
    .el-input {
      flex: 1;
    }
  }
  
  .tags-list {
    max-height: 300px;
    overflow-y: auto;
    
    .tag-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 10px 12px;
      border-radius: 6px;
      transition: background 0.2s;
      
      &:hover {
        background: #f5f5f5;
        
        .delete-btn {
          opacity: 1;
        }
      }
      
      .tag-info {
        display: flex;
        align-items: center;
        gap: 8px;
        
        .el-icon {
          font-size: 14px;
          color: #8f959e;
        }
        
        .tag-name {
          font-size: 14px;
          color: #1f2329;
        }
      }
      
      .delete-btn {
        opacity: 0;
        transition: opacity 0.2s;
        color: #f56c6c;
        
        &:hover {
          color: #f56c6c;
          background: #fef0f0;
        }
      }
    }
    
    .empty-tags {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 40px;
      color: #8f959e;
      
      .el-icon {
        font-size: 40px;
        margin-bottom: 12px;
      }
      
      span {
        font-size: 14px;
      }
    }
  }
}

/* 重命名弹窗样式 */
/* KB Settings Dialog Styles */
.kb-settings-dialog {
  .el-dialog__body {
    padding: 0;
  }
  
  .settings-tabs {
    border: none;
    box-shadow: none;
    
    .el-tabs__content {
      padding: 24px;
      height: 600px; /* Increase height for content */
      overflow-y: auto;
    }
    
    .el-tabs__header {
      background: #f5f7fa;
      border-bottom: 1px solid #e4e7ed;
      
      .el-tabs__item {
        height: 48px;
        line-height: 48px;
        font-weight: 500;
        
        &.is-active {
          background: white;
          border-bottom-color: white;
          font-weight: 600;
        }
      }
    }
  }
  
  .setting-section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    padding: 0 4px;
    font-weight: 600;
    color: #1f2329;
    
    .section-title {
      font-size: 15px;
    }
    
    .el-icon {
      font-size: 14px;
      color: #909399;
      cursor: pointer;
    }
  }
  
  /* Wizard Styles Mapped to Dialog */
  .segment-settings-content {
    padding: 12px 0;

    .mode-container {
      background: white;
      border: 2px solid #e5e7eb;
      border-radius: 8px;
      margin-bottom: 12px;
      cursor: pointer;
      transition: all 0.2s;

      &:last-child {
        margin-bottom: 0;
      }

      &:hover {
        border-color: #93c5fd;
      }

      &.active {
        cursor: default;
      }

      &.general-mode.active {
        border-color: #3b82f6;
        background: #f8faff;
      }

      &.parent-child-mode.active {
        border-color: #f97316;
        background: #fffbf5;
      }

      .mode-header {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 12px;
      }

      .mode-content {
        padding: 0 12px 12px 12px;
        cursor: default;
      }

      .mode-icon {
        width: 32px;
        height: 32px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 16px;

        &.blue {
          background: #3b82f6;
        }

        &.orange {
          background: #f97316;
        }
      }

      .mode-info {
        display: flex;
        flex-direction: column;
        gap: 2px;

        .mode-name {
          font-size: 14px;
          font-weight: 600;
          color: #1f2329;
        }

        .mode-desc-text {
          font-size: 12px;
          color: #8f959e;
        }
      }

      // 三列输入
      .segment-inputs-row {
        display: flex;
        gap: 16px;
        margin-bottom: 12px;

        &.two-cols {
          .segment-input-item {
            flex: 1;
          }
        }

        .segment-input-item {
          flex: 1;

          .input-label {
            display: flex;
            align-items: center;
            gap: 4px;
            font-size: 14px;
            font-weight: 600;
            color: #1f2329;
            margin-bottom: 6px;

            .help-icon {
              font-size: 14px;
              color: #9ca3af;
              cursor: help;
            }
          }

          .el-input, .el-input-number {
            width: 100%;
          }

          .input-with-suffix {
            display: flex;
            align-items: center;
            gap: 8px;

            .el-input-number {
              flex: 1;
            }

            .input-suffix {
              font-size: 13px;
              color: #6b7280;
              white-space: nowrap;
            }
          }
        }
      }

      // 文本预处理规则
      .preprocess-section {
        margin-bottom: 8px;

        .preprocess-title {
          font-size: 14px;
          font-weight: 600;
          color: #1f2329;
          margin-bottom: 6px;
        }

        .preprocess-checkboxes {
          display: flex;
          flex-wrap: wrap;
          gap: 12px;

          .el-checkbox {
            margin-right: 0;

            :deep(.el-checkbox__label) {
              font-size: 13px;
              color: #374151;
            }
          }
        }
      }

      // Q&A 分段选项
      .qa-segment-option {
        display: flex;
        align-items: center;
        margin-bottom: 8px;

        .el-checkbox {
          margin-right: 0;

          :deep(.el-checkbox__label) {
            font-size: 13px;
            color: #374151;
          }
        }

        .help-icon {
          font-size: 14px;
          color: #9ca3af;
          margin-left: 8px;
          cursor: help;
        }
      }

      // 父子分段设置
      .parent-child-section {
        margin-bottom: 10px;

        &:last-child {
          margin-bottom: 0;
        }

        .section-header {
          margin-bottom: 6px;

          .section-title {
            font-size: 14px;
            font-weight: 600;
            color: #1f2329;
          }
        }

        .parent-type-options {
          display: flex;
          gap: 12px;
          margin-bottom: 12px;

          .type-option {
            flex: 1;
            padding: 12px 16px;
            background: white;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s;

            &:hover {
              border-color: #f97316;
            }

            &.active {
              border-color: #f97316;
              background: #fff7ed;
            }

            .el-radio {
              :deep(.el-radio__label) {
                font-size: 13px;
                color: #374151;
              }
            }
          }
        }
      }
    }
  }

  /* 索引方式卡片 - Index Mode Styles */
  .index-mode-cards {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
    padding: 0 12px;

    .mode-card {
      flex: 1;
      border: 2px solid #e8e8e8;
      border-radius: 8px;
      padding: 16px;
      cursor: pointer;
      transition: all 0.2s;
      background: white;

      &:hover:not(.disabled) {
        border-color: #d0d0d0;
      }

      &.active {
        border-color: #4285f4;
        background: #f0f7ff;
      }

      &.disabled {
        cursor: not-allowed;
        opacity: 0.6;
        background: #f5f5f5;
      }

      .card-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;

        .card-icon {
          width: 32px;
          height: 32px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          font-size: 16px;

          &.orange {
            background: #ff9500;
          }

          &.blue {
            background: #4285f4;
          }
        }

        .card-title-section {
          display: flex;
          align-items: center;
          gap: 8px;

          .card-title {
            font-size: 14px;
            font-weight: 600;
            color: #1f2329;
          }
        }
      }

      .card-desc {
        font-size: 13px;
        color: #8f959e;
        line-height: 1.5;
      }
    }
  }
  
  /* Index Mode Notice */
  .index-mode-notice {
    margin: 0 12px 16px 12px;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    background: #fff7e6;
    border: 1px solid #ffd591;
    border-radius: 4px;
    font-size: 12px;
    color: #fa8c16;
    
    .notice-icon {
      font-size: 14px;
    }
  }

  /* 检索设置内容区域 - 与召回测试保持一致 */
  .retrieval-settings-content {
    padding: 0; /* Remove padding as it's now inside collapsible content */
    
    .retrieval-header-row {
      display: none; /* Hide header as we have block title */
    }
  }

  /* Collapsible Blocks matching Wizard */
  .settings-block {
    background: white;
    border: 1px solid #e8e8e8;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 16px;

    &.collapsible-block {
      padding: 0;
      overflow: hidden;
      border: 1px solid #e8e8e8;
      border-radius: 8px;
      background: #fafafa;

      .block-title-row.clickable {
        cursor: pointer;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 16px;
        margin-bottom: 0;
        background: #fafafa;
        transition: background 0.2s;

        &:hover {
          background: #f0f0f0;
          .block-title { color: #4285f4; }
        }

        .block-title {
          font-size: 14px;
          font-weight: 600;
          color: #1f2329;
        }

        .collapse-icon {
          font-size: 12px;
          color: #8f959e;
          transition: transform 0.3s ease;
          &.expanded { transform: rotate(180deg); }
        }
      }

      .collapsible-content {
        padding: 12px 16px;
        border-top: 1px solid #e8e8e8;
        background: white;
      }
    }
  }

  .dialog-settings-container {
      padding-bottom: 20px;
  }

  /* 检索选项卡片 - 与召回测试保持一致 */
  .retrieval-option-card {
    padding: 10px 14px;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    margin-bottom: 8px;
    
    &:hover {
      border-color: #c0c4cc;
    }
    
    &.active {
      border-color: #409eff;
      background: #fafbfc;
    }
    
    .option-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 6px;
    }
    
    .option-icon {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      
      &.purple {
        background: #f3e8ff;
        color: #9333ea;
      }
      
      &.blue {
        background: #e0f2fe;
        color: #0284c7;
      }
      
      &.green {
        background: #dcfce7;
        color: #16a34a;
      }
    }
    
    .option-title {
      font-size: 14px;
      font-weight: 500;
      color: #303133;
    }
    
    .option-desc {
      font-size: 12px;
      color: #909399;
      line-height: 1.4;
    }
    
    .recommend-tag {
      margin-left: 8px;
      font-size: 11px;
    }
    
    .option-detail {
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px solid #e4e7ed;
    }
    
    .rerank-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
    }
    
    .rerank-label {
      font-size: 14px;
      color: #303133;
    }
    
    .rerank-model-row {
      margin-bottom: 10px;
    }
    
    .params-row {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    
    .param-item {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    
    .param-label {
      font-size: 13px;
      color: #606266;
      display: flex;
      align-items: center;
      gap: 4px;
    }
    
    .param-label-row {
      display: flex;
      align-items: center;
      gap: 2px;
      
      .el-checkbox {
        margin-right: 0;
      }
      
      .el-checkbox :deep(.el-checkbox__label) {
        display: none;
      }
    }
    
    .param-input-row {
      display: flex;
      align-items: center;
    }
    
    .help-icon {
      font-size: 14px;
      color: #9ca3af;
    }
  }
  
  /* 混合检索模式选择器 */
  .hybrid-mode-selector {
    display: flex;
    gap: 10px;
    margin-bottom: 10px;
  }
  
  .hybrid-mode-card {
    flex: 1;
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 10px;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    
    &:hover {
      border-color: #c0c4cc;
    }
    
    &.active {
      border-color: #409eff;
      background: #f0f9ff;
    }
    
    .hybrid-mode-icon {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      
      &.blue {
        background: #e0f2fe;
        color: #0284c7;
      }
      
      &.purple {
        background: #f3e8ff;
        color: #9333ea;
      }
    }
    
    .hybrid-mode-content {
      flex: 1;
      
      .hybrid-mode-title {
        font-size: 13px;
        font-weight: 500;
        color: #303133;
        margin-bottom: 4px;
      }
      
      .hybrid-mode-desc {
        font-size: 12px;
        color: #909399;
        line-height: 1.4;
      }
    }
    
    .hybrid-mode-radio {
      margin-left: auto;
      
      :deep(.el-radio__label) {
        display: none;
      }
    }
  }
  
  /* 权重滑块区域 */
  .weight-slider-section {
    margin-bottom: 10px;
    
    .weight-labels {
      display: flex;
      justify-content: space-between;
      margin-top: 4px;
      
      .weight-label {
        font-size: 12px;
        
        &.semantic {
          color: #409eff;
        }
        
        &.keyword {
          color: #67c23a;
        }
      }
    }
  }

  /* Index Mode Cards (Previous Style for other tabs) */
  .index-mode-cards {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
    
    .mode-card {
      flex: 1;
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      padding: 16px;
      cursor: pointer;
      position: relative;
      display: flex;
      align-items: flex-start;
      gap: 12px;
      transition: all 0.2s;
      
      &:hover {
        border-color: #409eff;
        background: #f0f7ff;
      }
      
      &.active {
        border-color: #409eff;
        background: #f0f7ff;
        box-shadow: 0 2px 12px 0 rgba(64, 158, 255, 0.1);
      }
      
      .mode-icon {
        width: 32px;
        height: 32px;
        border-radius: 6px;
        background: #f5f7fa;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #606266;
        font-size: 18px;
        flex-shrink: 0;
        
        &.orange { color: #fa8c16; background: #fff7e6; }
        &.blue { color: #1890ff; background: #e6f7ff; }
      }
      
      .mode-info {
        flex: 1;
        
        .mode-title {
          font-size: 14px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 4px;
        }
        
        .mode-desc {
          font-size: 12px;
          color: #909399;
          line-height: 1.5;
        }
      }
      
      .mode-tag {
        position: absolute;
        top: 8px;
        right: 8px;
        font-size: 12px;
        color: #fa8c16;
        background: #fff7e6;
        padding: 2px 6px;
        border-radius: 4px;
      }
      
      .mode-radio {
        position: absolute;
        right: 16px;
        top: 50%;
        transform: translateY(-50%);
        margin-right: 0;
      }
    }
  }
  
  /* Form Items & Layout */
  .params-row {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 16px;
    
    .el-form-item {
      margin-bottom: 12px;
      &:last-child { margin-bottom: 0; }
    }
  }
  
  .unit-text {
    margin-left: 8px;
    color: #909399;
    font-size: 13px;
  }
  
  .slider-row {
    display: flex;
    align-items: center;
    width: 100%;
    
    .el-slider {
      flex: 1;
      margin-right: 12px;
    }
  }
  
  .help-text {
    font-size: 12px;
    color: #909399;
    margin-top: 4px;
  }
  
  .embedding-model-section {
    background: #f8f9fa;
    padding: 16px;
    border-radius: 8px;
    margin-top: 16px;
    
    .section-label {
      font-size: 14px;
      font-weight: 500;
      color: #606266;
      margin-bottom: 8px;
    }
    
    .info-text {
      display: flex;
      align-items: center;
      gap: 6px;
      margin-top: 8px;
      font-size: 12px;
      color: #909399;
    }
  }
}


.rename-popover {
  padding: 8px;
  
  .rename-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 16px;
  }
  
  .rename-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    margin-top: 16px;
    
    .el-button {
      padding: 8px 20px;
      border-radius: 6px;
    }
    
    .confirm-btn {
      background: #409eff !important;
      background-color: #409eff !important;
      background-image: none !important;
      border-color: #409eff !important;
      color: #fff !important;
      
      &:hover, &:focus {
        background: #66b1ff !important;
        background-color: #66b1ff !important;
        background-image: none !important;
        border-color: #66b1ff !important;
      }
    }
  }
}
  /* Recall Test Dialog Styles */
.recall-test-dialog {
  .el-dialog__body {
    padding: 0 !important;
    margin: 0 !important;
  }
}

.recall-layout {
  display: flex;
  height: 600px;
  border-top: 1px solid #dcdfe6;
}

.recall-left-panel {
  flex: 0 0 450px;
  border-right: 1px solid #dcdfe6;
  padding: 24px;
  display: flex;
  flex-direction: column;
  background-color: #fff;
}

.recall-right-panel {
  flex: 1;
  padding: 24px;
  background-color: #f7f9fb;
  overflow-y: auto;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  
  .panel-title {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
  }
}

.settings-trigger-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #606266;
  font-size: 13px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.2s;
  
  &:hover {
    background-color: #f5f7fa;
    color: #409eff;
  }
  
  .mode-text {
    margin-left: 2px;
  }
}

.source-input-card {
  border: 1px solid #797bff; 
  border-radius: 8px;
  background: #fff;
  padding: 12px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px 0 rgba(121, 123, 255, 0.1);

  .input-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    
    .header-label {
      font-size: 14px;
      font-weight: 600;
      color: #303133;
    }

    .settings-trigger-btn {
      display: flex;
      align-items: center;
      gap: 4px;
      padding: 4px 8px;
      height: 24px;
      font-size: 12px;
      color: #606266;
      border-radius: 4px;
      transition: all 0.2s;
      background-color: #f5f7fa;

      &:hover {
        background-color: #e6f7ff;
        color: #409eff;
      }

      .btn-icon-left { font-size: 14px; margin-right: 2px; }
      .btn-icon-right { font-size: 12px; margin-left: 2px; color: #909399; }
      
      &:hover .btn-icon-right { color: #409eff; }
    }
  }
  
  .custom-textarea {
     :deep(.el-textarea__inner) {
       border: none;
       box-shadow: none;
       padding: 0;
       font-size: 14px;
       color: #606266;
       &::placeholder {
         color: #c0c4cc;
       }
     }
  }
  
  .input-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 8px;
    
    .char-count {
      font-size: 12px;
      color: #909399;
      background: #f5f7fa;
      padding: 2px 8px;
      border-radius: 4px;
    }
  }
}

.history-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  
  .section-title {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 12px;
  }
  
  .history-table-header {
    display: flex;
    padding: 8px 12px;
    background: #f5f7fa;
    border-radius: 4px;
    margin-bottom: 8px;
    font-size: 12px;
    color: #909399;
    
    .col-source { width: 120px; }
    .col-text { flex: 1; padding-right: 12px; }
    .col-time { width: 120px; text-align: right; }
  }
  
  .history-list-body {
    flex: 1;
    overflow-y: auto;
    
    .history-item {
      display: flex;
      padding: 12px;
      font-size: 13px;
      color: #606266;
      cursor: pointer;
      border-bottom: 1px solid #ebeef5;
      transition: all 0.2s;
      
      &:hover {
        background-color: #f5f7fa;
      }
      
      .col-source { 
         width: 120px; 
         display: flex; 
         align-items: center; 
         gap: 4px;
         color: #606266;
         .el-icon { font-size: 14px; }
      }
      .col-text { 
        flex: 1; 
        overflow: hidden; 
        text-overflow: ellipsis; 
        white-space: nowrap; 
        padding-right: 12px; 
      }
      .col-time { width: 120px; text-align: right; color: #909399; }
    }
  }
}

.recall-right-panel {
  .empty-result-state {
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    color: #909399;
    
    .empty-icon {
      font-size: 48px;
      margin-bottom: 16px;
      color: #dcdfe6;
    }
    
    .empty-text {
      font-size: 14px;
    }
  }
  
  .results-list {
     .results-header {
       font-size: 14px;
       font-weight: 600;
       color: #303133;
       margin-bottom: 16px;
     }
     
     .result-card-item {
       background: #fff;
       border-radius: 8px;
       padding: 16px;
       margin-bottom: 12px;
       box-shadow: 0 1px 4px 0 rgba(0,0,0,0.05);
       border: 1px solid #ebeef5;
       
       .result-card-header {
         display: flex;
         align-items: center;
         gap: 8px;
         margin-bottom: 8px;
         
         .result-doc-title {
           font-weight: 500;
           font-size: 14px;
           color: #303133;
         }
       }
       
       .result-content {
         font-size: 13px;
         color: #606266;
         line-height: 1.6;
         margin-bottom: 8px;
         display: -webkit-box;
         -webkit-line-clamp: 3;
         -webkit-box-orient: vertical;
         overflow: hidden;
       }
       
       .result-meta {
         font-size: 12px;
         color: #909399;
         display: flex;
         gap: 12px;
       }
     }
  }
}

.recall-settings-popover {
  .popover-title {
    font-size: 14px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ebeef5;
  }
}

// 召回测试设置对话框样式
.recall-settings-dialog {
  :deep(.el-dialog__body) {
    padding: 20px 24px 32px;
  }

  .retrieval-headers {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 12px;
  }

  .retrieval-option-card {
    padding: 10px 14px;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
    margin-bottom: 12px;
    
    &:hover {
      border-color: #c0c4cc;
    }
    
    &.active {
      border-color: #409eff;
      background: #fafbfc;
    }
    
    .option-header {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 6px;
    }
    
    .option-icon {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      
      &.purple { background: #f3e8ff; color: #9333ea; }
      &.blue { background: #e0f2fe; color: #0284c7; }
      &.green { background: #dcfce7; color: #16a34a; }
    }
    
    .option-title { font-size: 14px; font-weight: 500; color: #303133; }
    
    .option-desc { font-size: 12px; color: #909399; line-height: 1.4; }
    
    .recommend-tag { margin-left: 8px; font-size: 11px; }
    
    .option-detail {
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px solid #e4e7ed;
      cursor: default;
    }
    
    .rerank-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
      .rerank-label { font-size: 14px; color: #303133; }
    }
    
    .rerank-model-row { margin-bottom: 10px; }
    
    .params-row {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    
    .param-item {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    
    .param-label {
      font-size: 13px;
      color: #606266;
      display: flex;
      align-items: center;
      gap: 4px;
    }
    
    .param-label-row {
      display: flex;
      align-items: center;
      gap: 2px;
      .el-checkbox { margin-right: 0; }
      .el-checkbox :deep(.el-checkbox__label) { display: none; }
    }
    
    .param-input-row {
      display: flex;
      align-items: center;
    }
    
    .help-icon { font-size: 14px; color: #9ca3af; }
  }
  
  /* 混合检索模式选择器 */
  .hybrid-mode-selector {
    display: flex;
    gap: 10px;
    margin-bottom: 10px;
    
    .hybrid-mode-card {
      flex: 1;
      display: flex;
      align-items: flex-start;
      gap: 8px;
      padding: 10px;
      border: 1px solid #e4e7ed;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s;
      
      &:hover { border-color: #c0c4cc; }
      
      &.active { border-color: #409eff; background: #f0f9ff; }
      
      .hybrid-mode-icon {
        width: 28px;
        height: 28px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        
        &.blue { background: #e0f2fe; color: #0284c7; }
        &.purple { background: #f3e8ff; color: #9333ea; }
      }
      
      .hybrid-mode-content {
        flex: 1;
        .hybrid-mode-title { font-size: 13px; font-weight: 500; color: #303133; margin-bottom: 4px; }
        .hybrid-mode-desc { font-size: 12px; color: #909399; line-height: 1.4; }
      }
      
      .hybrid-mode-radio {
        margin-left: auto;
        :deep(.el-radio__label) { display: none; }
      }
    }
  }
  
  /* 权重滑块区域 */
  .weight-slider-section {
    margin-bottom: 10px;
    
    .weight-labels {
      display: flex;
      justify-content: space-between;
      margin-top: 4px;
      
      .weight-label {
        font-size: 12px;
        &.semantic { color: #409eff; }
        &.keyword { color: #67c23a; }
      }
    }
  }
}

/* 元数据管理对话框 */
.metadata-dialog {
  .metadata-dialog-content {
    padding: 0;
  }

  .metadata-desc {
    color: #606266;
    font-size: 14px;
    line-height: 1.6;
    margin: 0 0 16px 0;
  }

  .add-metadata-btn {
    width: 100%;
    margin-bottom: 20px;
  }

  .built-in-toggle {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #ebeef5;
  }

  .toggle-label {
    color: #606266;
    font-size: 14px;
  }

  .help-icon {
    color: #909399;
    font-size: 14px;
    cursor: pointer;
  }

  .metadata-fields-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .metadata-field-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: #f5f7fa;
    border-radius: 8px;
    border: 1px solid #e4e7ed;
  }

  .field-info {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .field-type-icon {
    color: #909399;
    font-size: 16px;
  }

  .field-name {
    color: #303133;
    font-size: 14px;
    font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
  }

  .field-type {
    color: #909399;
    font-size: 12px;
    margin-left: 8px;
  }

  .field-status {
    color: #67c23a;
    font-size: 12px;
  }

  .field-status.disabled {
    color: #909399;
  }

  .custom-fields {
    margin-top: 16px;
    padding-top: 16px;
    border-top: 1px solid #ebeef5;
  }

  .metadata-field-item.field-disabled {
    background: #fafafa;
    border-color: #ebeef5;
    
    .field-type-icon,
    .field-name,
    .field-type {
      color: #c0c4cc;
    }
  }
  
  .field-actions {
    display: flex;
    align-items: center;
    gap: 4px;
  }
  
  .field-action-btn {
    padding: 4px 8px;
    color: #909399;
    
    &:hover {
      color: #409eff;
    }
    
    &.delete-btn:hover {
      color: #f56c6c;
    }
  }
}

/* 新建元数据对话框 */
.add-metadata-dialog {
  .add-metadata-header {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .back-link {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 14px;
  }

  .dialog-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
  }

  .add-metadata-content {
    padding: 0;
  }

  .form-item {
    margin-bottom: 20px;
  }

  .form-label {
    display: block;
    font-size: 14px;
    color: #606266;
    margin-bottom: 8px;
  }

  .type-selector {
    display: flex;
    gap: 8px;
  }

  .type-option {
    flex: 1;
    padding: 10px 16px;
    text-align: center;
    border: 1px solid #dcdfe6;
    border-radius: 6px;
    cursor: pointer;
    font-size: 14px;
    color: #606266;
    transition: all 0.2s;

    &:hover {
      border-color: #409eff;
      color: #409eff;
    }

    &.active {
      border-color: #409eff;
      background: #ecf5ff;
      color: #409eff;
    }
  }

  .add-metadata-footer {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
  }
}

/* 文档列表checkbox列样式 */
.col-checkbox {
  width: 40px !important;
  min-width: 40px !important;
  max-width: 40px !important;
  text-align: center !important;
  padding: 8px 4px !important;
  vertical-align: middle !important;
  
  .el-checkbox {
    margin: 0 auto;
    display: flex;
    justify-content: center;
  }
}

th.col-checkbox,
td.col-checkbox {
  width: 40px !important;
  text-align: center !important;
}

/* 批量操作栏样式 */
.batch-action-bar {
  position: fixed;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1000;
  
  .batch-action-content {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 24px;
    background: #ffffff;
    border-radius: 8px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    border: 1px solid #e4e7ed;
  }
  
  .selected-count {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #409eff;
    font-weight: 500;
    font-size: 14px;
    
    .el-icon {
      font-size: 16px;
    }
  }
  
  .action-buttons {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .el-button {
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }
}

/* 批量操作栏动画 */
.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.3s ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(20px);
}

/* 文档状态指示器样式 */
.status-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }
  
  .status-text {
    font-size: 13px;
  }
  
  &.available {
    .status-dot {
      background-color: #67c23a;
    }
    .status-text {
      color: #67c23a;
    }
  }
  
  &.unavailable {
    .status-dot {
      background-color: #909399;
    }
    .status-text {
      color: #909399;
    }
  }
  
  &.pending {
    .status-dot {
      background-color: #e6a23c;
    }
    .status-text {
      color: #e6a23c;
    }
  }
  
  &.indexing {
    .status-dot {
      background-color: #409eff;
      animation: pulse 1.5s infinite;
    }
    .status-text {
      color: #409eff;
    }
  }
  
  &.error {
    .status-dot {
      background-color: #f56c6c;
    }
    .status-text {
      color: #f56c6c;
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* 添加文件向导样式 */
.add-file-wizard-dialog {
  .wizard-steps {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px 0 30px;
    border-bottom: 1px solid #ebeef5;
    margin-bottom: 20px;
  }
  
  .step-item {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .step-badge {
      padding: 4px 12px;
      border-radius: 20px;
      background: #e4e7ed;
      color: #909399;
      font-size: 12px;
      font-weight: 500;
    }
    
    .step-text {
      color: #909399;
      font-size: 14px;
    }
    
    &.active {
      .step-badge {
        background: #409eff;
        color: #fff;
      }
      .step-text {
        color: #303133;
      }
    }
    
    &.current .step-badge {
      box-shadow: 0 0 0 3px rgba(64, 158, 255, 0.2);
    }
  }
  
  .step-connector {
    width: 60px;
    height: 2px;
    background: #e4e7ed;
    margin: 0 12px;
    
    &.active {
      background: #409eff;
    }
  }
  
  .wizard-content {
    min-height: 300px;
    padding: 0 20px;
  }
  
  .wizard-section-title {
    font-size: 16px;
    font-weight: 500;
    color: #303133;
    margin: 0 0 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ebeef5;
  }
  
  .segment-settings {
    .setting-row {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 16px;
      
      label {
        width: 120px;
        color: #606266;
        font-size: 14px;
      }
      
      .setting-hint {
        color: #909399;
        font-size: 12px;
      }
    }
  }
  
  .clean-rules {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  
  .processing-status {
    display: flex;
    align-items: flex-start;
    gap: 20px;
    padding: 40px 20px;
    
    .processing-icon {
      font-size: 48px;
      color: #409eff;
    }
    
    .progress-info {
      flex: 1;
      
      .progress-status {
        margin-bottom: 12px;
        color: #606266;
      }
    }
  }
  
  .complete-status {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 0;
    
    .complete-icon {
      font-size: 64px;
      color: #67c23a;
      margin-bottom: 16px;
    }
    
    .complete-text {
      font-size: 18px;
      color: #303133;
      font-weight: 500;
    }
  }
  
  .ready-status {
    text-align: center;
    padding: 60px 0;
    
    p {
      color: #606266;
      font-size: 16px;
      margin: 0 0 8px;
    }
    
    .hint {
      color: #909399;
      font-size: 14px;
    }
  }
  
  .wizard-footer {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
  }
}
.markdown-body {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
  padding: 10px;
}

.markdown-body img {
  max-width: 100%;
  height: auto;
  border-radius: 4px;
  margin: 10px 0;
  display: block;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.markdown-body p {
  margin-bottom: 10px;
}

.markdown-body h1, .markdown-body h2, .markdown-body h3, .markdown-body h4 {
  margin-top: 20px;
  margin-bottom: 10px;
  font-weight: 600;
}
</style>
