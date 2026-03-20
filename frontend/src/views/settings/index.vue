<template>
  <div class="settings-page">
    <div class="page-header">
      <h2>系统设置</h2>
      <p class="subtitle">管理系统核心配置、模型服务及集成选项</p>
    </div>

    <el-row :gutter="24">
      <!-- LLM配置卡片 -->
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="setting-card" shadow="hover" @click="showLLMDialog = true">
          <div class="card-content">
            <div class="icon-wrapper llm">
              <el-icon><Cpu /></el-icon>
            </div>
            <div class="info">
              <h3>LLM 模型配置</h3>
              <p>配置大语言模型提供商及参数</p>
            </div>
            <div class="status">
              <el-tag :type="currentLLM.enabled ? 'success' : 'info'" size="small">
                {{ currentLLM.enabled ? '已启用' : '已禁用' }}
              </el-tag>
              <span class="provider-name">{{ getProviderName(currentLLM.provider) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 搜索引擎配置卡片 -->
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="setting-card" shadow="hover" @click="showSearchDialog = true">
          <div class="card-content">
            <div class="icon-wrapper search">
              <el-icon><Search /></el-icon>
            </div>
            <div class="info">
              <h3>搜索引擎配置</h3>
              <p>配置网络搜索服务及行为</p>
            </div>
            <div class="status">
              <el-tag :type="currentSearch.enabled ? 'success' : 'info'" size="small">
                {{ currentSearch.enabled ? '已启用' : '已禁用' }}
              </el-tag>
              <span class="provider-name">{{ getSearchProviderName(currentSearch.provider) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

        </el-card>
      </el-col>

      <!-- 视觉模型配置卡片 -->
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="setting-card" shadow="hover" @click="showVisualDialog = true">
          <div class="card-content">
            <div class="icon-wrapper visual">
              <el-icon><View /></el-icon>
            </div>
            <div class="info">
              <h3>视觉模型配置</h3>
              <p>配置OCR及图像理解模型</p>
            </div>
            <div class="status">
              <el-tag :type="currentVisual.enabled ? 'success' : 'info'" size="small">
                {{ currentVisual.enabled ? '已启用' : '已禁用' }}
              </el-tag>
              <span class="provider-name">{{ getVisualProviderName(currentVisual.provider) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 向量检索配置卡片 -->
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="setting-card" shadow="hover" @click="showVectorDialog = true">
          <div class="card-content">
            <div class="icon-wrapper vector">
              <el-icon><Connection /></el-icon>
            </div>
            <div class="info">
              <h3>向量检索配置</h3>
              <p>配置Embedding模型及向量库</p>
            </div>
            <div class="status">
              <el-tag :type="currentVector.enabled ? 'success' : 'info'" size="small">
                {{ currentVector.enabled ? '已启用' : '已禁用' }}
              </el-tag>
              <span class="provider-name">{{ getVectorProviderName(currentVector.provider) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 系统信息卡片 -->
      <el-col :xs="24" :sm="12" :md="6">
        <el-card class="setting-card" shadow="hover" @click="showSystemDialog = true">
          <div class="card-content">
            <div class="icon-wrapper system">
              <el-icon><Monitor /></el-icon>
            </div>
            <div class="info">
              <h3>系统信息</h3>
              <p>查看系统状态及版本信息</p>
            </div>
            <div class="status">
              <el-tag type="success" size="small">运行中</el-tag>
              <span class="provider-name">v1.0.0</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- LLM配置对话框 -->
    <el-dialog v-model="showLLMDialog" title="LLM 模型配置" width="800px" destroy-on-close @close="llmView = 'list'">
      <div v-if="llmView === 'list'" class="provider-list">
        <div class="list-header">
           <span>选择模型供应商</span>
           <el-switch v-model="llmSettings.enabled" active-text="启用LLM模块" />
        </div>
        <div class="provider-grid">
          <div 
            v-for="item in llmProviders" 
            :key="item.value" 
            class="provider-card"
            :class="{ active: currentLLM.provider === item.value }"
            @click="openLLMConfig(item.value)"
          >
            <div class="card-icon">
              <el-icon><component :is="getIconComponent(item.icon)" /></el-icon>
            </div>
            <div class="card-info">
              <div class="name-row">
                <h4>{{ item.label }}</h4>
                <el-tag v-if="currentLLM.provider === item.value" size="small" type="success">当前使用</el-tag>
              </div>
              <p>{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>
      
      <div v-else class="config-view">
        <div class="view-header">
           <el-button link @click="llmView = 'list'">
             <el-icon><ArrowLeft /></el-icon> 返回
           </el-button>
           <h3>{{ getProviderName(llmSettings.provider) }} 设置</h3>
        </div>
        <el-form :model="llmSettings" label-width="120px" v-loading="llmLoading">
          <el-form-item label="启用此模型">
             <!-- 这里的enabled实际上控制的是全局LLM开关，但在UI上我们可能希望表达为选择了这个provider -->
             <el-tag type="success">当前已选中</el-tag>
          </el-form-item>
          <el-form-item label="温度参数">
            <el-slider v-model="llmSettings.temperature" :min="0" :max="1" :step="0.1" show-input />
          </el-form-item>
          <el-form-item label="最大Token数">
            <el-input-number v-model="llmSettings.max_tokens" :min="100" :max="8000" :step="100" />
          </el-form-item>
          <el-form-item label="API地址">
            <el-input v-model="llmSettings.base_url" placeholder="https://api.openai.com/v1" />
          </el-form-item>
          <el-form-item label="API密钥">
            <el-input v-model="llmSettings.api_key" type="password" show-password />
          </el-form-item>
          <el-form-item label="模型名称">
            <el-input v-model="llmSettings.model" placeholder="gpt-3.5-turbo" />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer" v-if="llmView === 'config'">
          <el-button @click="testLLMConnection" :loading="llmTesting">测试连接</el-button>
          <div class="flex-grow"></div>
          <el-button @click="llmView = 'list'">返回列表</el-button>
          <el-button class="white-blue-btn" @click="saveLLMSettings" :loading="llmSaving">保存并启用</el-button>
        </div>
        <div class="dialog-footer" v-else>
           <el-button @click="showLLMDialog = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 搜索引擎配置对话框 -->
    <el-dialog v-model="showSearchDialog" title="搜索引擎配置" width="800px" destroy-on-close @close="searchView = 'list'">
      <div v-if="searchView === 'list'" class="provider-list">
        <div class="list-header">
           <span>选择搜索引擎</span>
           <el-switch v-model="searchSettings.enabled" active-text="启用网络搜索" />
        </div>
        <div class="provider-grid">
          <div 
            v-for="item in searchProviders" 
            :key="item.value" 
            class="provider-card"
            :class="{ active: currentSearch.provider === item.value }"
            @click="openSearchConfig(item.value)"
          >
            <div class="card-icon">
              <el-icon><component :is="getIconComponent(item.icon)" /></el-icon>
            </div>
            <div class="card-info">
              <div class="name-row">
                <h4>{{ item.label }}</h4>
                <el-tag v-if="currentSearch.provider === item.value" size="small" type="success">当前使用</el-tag>
              </div>
              <p>{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="config-view">
        <div class="view-header">
           <el-button link @click="searchView = 'list'">
             <el-icon><ArrowLeft /></el-icon> 返回
           </el-button>
           <h3>{{ getSearchProviderName(searchSettings.provider) }} 设置</h3>
        </div>
        <el-form :model="searchSettings" label-width="120px" v-loading="searchLoading">
           <el-form-item label="启用">
             <el-tag type="success">当前已选中</el-tag>
          </el-form-item>
          <el-form-item label="最大结果数">
            <el-input-number v-model="searchSettings.max_results" :min="1" :max="50" />
          </el-form-item>
          <el-form-item label="搜索语言">
            <el-select v-model="searchSettings.language">
              <el-option label="中文" value="zh" />
              <el-option label="英文" value="en" />
            </el-select>
          </el-form-item>
          <el-form-item v-if="searchSettings.provider === 'searxng'" label="SearXNG地址">
            <el-input v-model="searchSettings.searxng_url" placeholder="http://localhost:8080" />
          </el-form-item>
          <template v-if="searchSettings.provider === 'tavily'">
            <el-form-item label="Tavily API密钥">
              <el-input v-model="searchSettings.tavily_key" type="password" show-password />
            </el-form-item>
            <el-form-item label="搜索深度">
              <el-select v-model="searchSettings.tavily_depth">
                <el-option label="基础" value="basic" />
                <el-option label="高级" value="advanced" />
              </el-select>
            </el-form-item>
          </template>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer" v-if="searchView === 'config'">
          <el-button @click="testSearchConnection" :loading="searchTesting">测试连接</el-button>
          <div class="flex-grow"></div>
          <el-button @click="searchView = 'list'">返回列表</el-button>
          <el-button class="white-blue-btn" @click="saveSearchSettings" :loading="searchSaving">保存并启用</el-button>
        </div>
        <div class="dialog-footer" v-else>
           <el-button @click="showSearchDialog = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 向量检索配置对话框 -->
    <el-dialog v-model="showVectorDialog" title="向量检索配置" width="800px" destroy-on-close @close="vectorView = 'list'">
      <div v-if="vectorView === 'list'" class="provider-list">
        <div class="list-header">
           <span>选择向量服务</span>
           <el-switch v-model="vectorSettings.enabled" active-text="启用向量检索" />
        </div>
        <div class="provider-grid">
           <div 
            v-for="item in vectorProviders" 
            :key="item.value" 
            class="provider-card"
            :class="{ active: currentVector.provider === item.value }"
            @click="openVectorConfig(item.value)"
          >
            <div class="card-icon">
              <el-icon><component :is="getIconComponent(item.icon)" /></el-icon>
            </div>
            <div class="card-info">
              <div class="name-row">
                <h4>{{ item.label }}</h4>
                <el-tag v-if="currentVector.provider === item.value" size="small" type="success">当前使用</el-tag>
              </div>
              <p>{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>

       <div v-else class="config-view">
        <div class="view-header">
           <el-button link @click="vectorView = 'list'">
             <el-icon><ArrowLeft /></el-icon> 返回
           </el-button>
           <h3>{{ getVectorProviderName(vectorSettings.provider) }} 设置</h3>
        </div>
        <el-form :model="vectorSettings" label-width="120px" v-loading="vectorLoading">
          <el-form-item label="启用">
             <el-tag type="success">当前已选中</el-tag>
          </el-form-item>
          <el-form-item v-if="vectorSettings.provider === 'xinference'" label="Xinference地址">
            <el-input v-model="vectorSettings.xinference_url" placeholder="http://localhost:9997" />
          </el-form-item>
          <template v-if="vectorSettings.provider === 'siliconflow' || vectorSettings.provider === 'openai'">
            <el-form-item label="API地址">
              <el-input v-model="vectorSettings.api_base_url" placeholder="https://api.siliconflow.cn/v1" />
            </el-form-item>
            <el-form-item label="API密钥">
              <el-input v-model="vectorSettings.api_key" type="password" show-password placeholder="请输入API密钥" />
            </el-form-item>
          </template>
          <el-form-item label="Embedding模型">
            <el-input v-model="vectorSettings.embedding_model" placeholder="bge-large-zh-v1.5" />
          </el-form-item>
          <el-form-item label="Rerank模型">
            <el-input v-model="vectorSettings.rerank_model" placeholder="bge-reranker-large" />
          </el-form-item>
          <el-form-item label="向量检索Top K">
            <el-input-number v-model="vectorSettings.vector_top_k" :min="1" :max="100" />
          </el-form-item>
          <el-form-item label="Rerank Top K">
            <el-input-number v-model="vectorSettings.rerank_top_k" :min="1" :max="50" />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer" v-if="vectorView === 'config'">
          <el-button @click="testVectorConnection" :loading="vectorTesting">测试连接</el-button>
          <div class="flex-grow"></div>
          <el-button @click="vectorView = 'list'">返回列表</el-button>
          <el-button class="white-blue-btn" @click="saveVectorSettings" :loading="vectorSaving">保存并启用</el-button>
        </div>
         <div class="dialog-footer" v-else>
           <el-button @click="showVectorDialog = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>

    </el-dialog>

    <!-- 视觉模型配置对话框 -->
    <el-dialog v-model="showVisualDialog" title="视觉模型配置" width="800px" destroy-on-close @close="visualView = 'list'">
      <div v-if="visualView === 'list'" class="provider-list">
        <div class="list-header">
           <span>选择视觉模型</span>
           <el-switch v-model="visualSettings.enabled" active-text="启用视觉模块" />
        </div>
        <div class="provider-grid">
           <div 
            v-for="item in visualProviders" 
            :key="item.value" 
            class="provider-card"
            :class="{ active: currentVisual.provider === item.value }"
            @click="openVisualConfig(item.value)"
          >
            <div class="card-icon">
              <el-icon><component :is="getIconComponent(item.icon)" /></el-icon>
            </div>
            <div class="card-info">
              <div class="name-row">
                <h4>{{ item.label }}</h4>
                <el-tag v-if="currentVisual.provider === item.value" size="small" type="success">当前使用</el-tag>
              </div>
              <p>{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </div>

       <div v-else class="config-view">
        <div class="view-header">
           <el-button link @click="visualView = 'list'">
             <el-icon><ArrowLeft /></el-icon> 返回
           </el-button>
           <h3>{{ getVisualProviderName(visualSettings.provider) }} 设置</h3>
        </div>
        <el-form :model="visualSettings" label-width="120px" v-loading="visualLoading">
          <el-form-item label="启用">
             <el-tag type="success">当前已选中</el-tag>
          </el-form-item>
          <el-form-item label="API地址">
            <el-input v-model="visualSettings.api_base_url" placeholder="http://localhost:8000/api/ocr" />
          </el-form-item>
          <el-form-item label="API密钥">
            <el-input v-model="visualSettings.api_key" type="password" show-password placeholder="如有需要请填写" />
          </el-form-item>
          <el-form-item label="模型名称">
            <el-input v-model="visualSettings.model_name" placeholder="PaddleOCR-VL" />
          </el-form-item>
          <el-form-item label="超时时间(秒)">
            <el-input-number v-model="visualSettings.timeout" :min="5" :max="120" />
          </el-form-item>
        </el-form>
      </div>

      <template #footer>
        <div class="dialog-footer" v-if="visualView === 'config'">
          <el-button @click="testVisualConnection" :loading="visualTesting">测试连接</el-button>
          <div class="flex-grow"></div>
          <el-button @click="visualView = 'list'">返回列表</el-button>
          <el-button class="white-blue-btn" @click="saveVisualSettings" :loading="visualSaving">保存并启用</el-button>
        </div>
         <div class="dialog-footer" v-else>
           <el-button @click="showVisualDialog = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 系统信息对话框 -->
    <el-dialog v-model="showSystemDialog" title="系统信息与维护" width="600px" destroy-on-close>
      <el-descriptions :column="1" border>
        <el-descriptions-item label="系统名称">河北大学智脑后台</el-descriptions-item>
        <el-descriptions-item label="版本">v1.0.0</el-descriptions-item>
        <el-descriptions-item label="后端地址">http://localhost:8000</el-descriptions-item>
        <el-descriptions-item label="前端地址">http://localhost:3000</el-descriptions-item>
        <el-descriptions-item label="数据库">PostgreSQL 16</el-descriptions-item>
        <el-descriptions-item label="缓存">Redis 7</el-descriptions-item>
        <el-descriptions-item label="向量数据库">Qdrant</el-descriptions-item>
        <el-descriptions-item label="任务队列">Celery + Redis</el-descriptions-item>
      </el-descriptions>

      <div class="maintenance-actions">
        <h3>维护操作</h3>
        <div class="actions">
          <el-button type="danger" @click="handleClearCache" plain>
            <el-icon><Delete /></el-icon>
            清空缓存
          </el-button>
          <el-button type="warning" @click="handleRestartServices" plain>
            <el-icon><Refresh /></el-icon>
            重启服务
          </el-button>
        </div>
      </div>
      
      <template #footer>
        <div class="dialog-footer" style="justify-content: flex-end;">
           <el-button @click="showSystemDialog = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Refresh, Cpu, Search, Connection, Monitor, ArrowLeft, Setting, View } from '@element-plus/icons-vue'
import {
  getLLMSettings, updateLLMSettings, testLLMConnection as testLLM,
  getSearchSettings, updateSearchSettings, testSearchConnection as testSearch,
  getVectorSettings, updateVectorSettings, testVectorConnection as testVector,
  getVisualSettings, updateVisualSettings, testVisualConnection as testVisual,
  type LLMSettings, type SearchSettings, type VectorSettings, type VisualSettings
} from '@/api/settings'

// 对话框可见性
const showLLMDialog = ref(false)
const showSearchDialog = ref(false)
const showVectorDialog = ref(false)
const showVisualDialog = ref(false)
const showSystemDialog = ref(false)

// 视图状态
const llmView = ref<'list' | 'config'>('list')
const searchView = ref<'list' | 'config'>('list')
const vectorView = ref<'list' | 'config'>('list')
const visualView = ref<'list' | 'config'>('list')

// LLM配置 - 分离当前生效配置和编辑中的配置
const currentLLM = ref<LLMSettings>({
  provider: 'openai',
  enabled: true,
  temperature: 0.7,
  max_tokens: 1000,
  base_url: 'https://api.openai.com/v1',
  api_key: '',
  model: 'gpt-3.5-turbo'
})

const llmSettings = ref<LLMSettings>({
  provider: 'openai',
  enabled: true,
  temperature: 0.7,
  max_tokens: 1000,
  base_url: 'https://api.openai.com/v1',
  api_key: '',
  model: 'gpt-3.5-turbo'
})
const llmLoading = ref(false)
const llmSaving = ref(false)
const llmTesting = ref(false)

const llmProviders = [
  { label: 'OpenAI', value: 'openai', icon: 'Connection', desc: 'OpenAI 官方或者是兼容 OpenAI 协议的模型服务' },
  { label: 'Ollama', value: 'ollama', icon: 'Cpu', desc: '本地运行的大语言模型，支持 Llama 2, Mistral 等' },
  { label: 'Xinference', value: 'xinference', icon: 'Monitor', desc: 'Xorbits Inference 推理框架，支持多种模型' },
  { label: '自定义', value: 'custom', icon: 'Setting', desc: '自定义 HTTP 接口连接' }
]

// 搜索引擎配置 - 分离当前生效配置和编辑中的配置
const currentSearch = ref<SearchSettings>({
  provider: 'searxng',
  enabled: true,
  max_results: 10,
  language: 'zh',
  searxng_url: 'http://localhost:8080',
  tavily_key: '',
  tavily_depth: 'basic'
})

const searchSettings = ref<SearchSettings>({
  provider: 'searxng',
  enabled: true,
  max_results: 10,
  language: 'zh',
  searxng_url: 'http://localhost:8080',
  tavily_key: '',
  tavily_depth: 'basic'
})
const searchLoading = ref(false)
const searchSaving = ref(false)
const searchTesting = ref(false)

const searchProviders = [
  { label: 'SearXNG', value: 'searxng', icon: 'Search', desc: '免费开源的元搜索引擎，聚合多个搜索结果' },
  { label: 'Tavily', value: 'tavily', icon: 'Connection', desc: '专为 AI 搜索优化的商业搜索引擎 API' }
]

// 向量检索配置 - 分离当前生效配置和编辑中的配置
const currentVector = ref<VectorSettings>({
  enabled: true,
  provider: 'xinference',
  xinference_url: 'http://localhost:9997',
  embedding_model: 'bge-large-zh-v1.5',
  rerank_model: 'bge-reranker-large',
  vector_top_k: 20,
  rerank_top_k: 5,
  api_key: '',
  api_base_url: 'https://api.siliconflow.cn/v1'
})

const vectorSettings = ref<VectorSettings>({
  enabled: true,
  provider: 'xinference',
  xinference_url: 'http://localhost:9997',
  embedding_model: 'bge-large-zh-v1.5',
  rerank_model: 'bge-reranker-large',
  vector_top_k: 20,
  rerank_top_k: 5,
  api_key: '',
  api_base_url: 'https://api.siliconflow.cn/v1'
})
const vectorLoading = ref(false)
const vectorSaving = ref(false)
const vectorTesting = ref(false)

const vectorProviders = [
  { label: 'Xinference', value: 'xinference', icon: 'Monitor', desc: '本地运行的 Xinference 推理框架' },
  { label: '硅基流动', value: 'siliconflow', icon: 'Connection', desc: 'SiliconFlow 提供的云端向量服务' },
  { label: 'OpenAI兼容', value: 'openai', icon: 'Cpu', desc: '兼容 OpenAI Embedding API 的服务' }
]

// 视觉模型配置 - 分离当前生效配置和编辑中的配置
const currentVisual = ref<VisualSettings>({
  enabled: true,
  provider: 'paddleocr_vl',
  api_base_url: 'http://localhost:8000/api/ocr',
  api_key: '',
  model_name: 'PaddleOCR-VL',
  timeout: 30
})

const visualSettings = ref<VisualSettings>({
  enabled: true,
  provider: 'paddleocr_vl',
  api_base_url: 'http://localhost:8000/api/ocr',
  api_key: '',
  model_name: 'PaddleOCR-VL',
  timeout: 30
})
const visualLoading = ref(false)
const visualSaving = ref(false)
const visualTesting = ref(false)

const visualProviders = [
  { label: 'PaddleOCR-VL', value: 'paddleocr_vl', icon: 'Monitor', desc: 'PaddleOCR 视觉语言模型接口' },
  { label: 'OpenAI Vision', value: 'openai_vision', icon: 'Connection', desc: 'OpenAI GPT-4o 等视觉模型' }
]

// 辅助函数：获取显示名称
const getProviderName = (provider: string) => {
  const map: Record<string, string> = {
    'openai': 'OpenAI',
    'ollama': 'Ollama',
    'xinference': 'Xinference',
    'custom': '自定义'
  }
  return map[provider] || provider
}

const getSearchProviderName = (provider: string) => {
  const map: Record<string, string> = {
    'searxng': 'SearXNG',
    'tavily': 'Tavily'
  }
  return map[provider] || provider
}

const getVectorProviderName = (provider: string) => {
  const map: Record<string, string> = {
    'xinference': 'Xinference',
    'siliconflow': '硅基流动',
    'openai': 'OpenAI兼容'
  }
  return map[provider] || provider
}

// 加载配置
const loadLLMSettings = async () => {
  llmLoading.value = true
  try {
    const data = await getLLMSettings()
    currentLLM.value = { ...data }
    llmSettings.value = { ...data }
  } catch (error: any) {
    console.error('加载LLM配置失败:', error)
  } finally {
    llmLoading.value = false
  }
}

const loadSearchSettings = async () => {
  searchLoading.value = true
  try {
    const data = await getSearchSettings()
    currentSearch.value = { ...data }
    searchSettings.value = { ...data }
  } catch (error: any) {
    console.error('加载搜索引擎配置失败:', error)
  } finally {
    searchLoading.value = false
  }
}

const loadVectorSettings = async () => {
  vectorLoading.value = true
  try {
    const data = await getVectorSettings()
    currentVector.value = { ...data }
    vectorSettings.value = { ...data }
  } catch (error: any) {
    console.error('加载向量检索配置失败:', error)
  } finally {
    vectorLoading.value = false
  }
}

const loadVisualSettings = async () => {
  visualLoading.value = true
  try {
    const data = await getVisualSettings()
    currentVisual.value = { ...data }
    visualSettings.value = { ...data }
  } catch (error: any) {
    console.error('加载视觉模型配置失败:', error)
  } finally {
    visualLoading.value = false
  }
}

// 保存配置
const saveLLMSettings = async () => {
  llmSaving.value = true
  try {
    const updated = await updateLLMSettings(llmSettings.value)
    currentLLM.value = { ...updated }
    ElMessage.success('LLM配置已保存并启用')
    showLLMDialog.value = false
  } catch (error: any) {
    ElMessage.error('保存LLM配置失败: ' + (error.message || '未知错误'))
  } finally {
    llmSaving.value = false
  }
}

const saveSearchSettings = async () => {
  searchSaving.value = true
  try {
    const updated = await updateSearchSettings(searchSettings.value)
    currentSearch.value = { ...updated }
    ElMessage.success('搜索引擎配置已保存并启用')
    showSearchDialog.value = false
  } catch (error: any) {
    ElMessage.error('保存搜索引擎配置失败: ' + (error.message || '未知错误'))
  } finally {
    searchSaving.value = false
  }
}

const saveVectorSettings = async () => {
  vectorSaving.value = true
  try {
    const updated = await updateVectorSettings(vectorSettings.value)
    currentVector.value = { ...updated }
    ElMessage.success('向量检索配置已保存并启用')
    showVectorDialog.value = false
  } catch (error: any) {
    ElMessage.error('保存向量检索配置失败: ' + (error.message || '未知错误'))
  } finally {
    vectorSaving.value = false
  }
}

const saveVisualSettings = async () => {
  visualSaving.value = true
  try {
    const updated = await updateVisualSettings(visualSettings.value)
    currentVisual.value = { ...updated }
    ElMessage.success('视觉模型配置已保存并启用')
    showVisualDialog.value = false
  } catch (error: any) {
    ElMessage.error('保存视觉模型配置失败: ' + (error.message || '未知错误'))
  } finally {
    visualSaving.value = false
  }
}

// 切换配置视图
const openLLMConfig = (provider: string) => {
  // 如果点击的是当前正在使用的provider，加载当前配置
  if (provider === currentLLM.value.provider) {
    llmSettings.value = { ...currentLLM.value }
  } else {
    // 如果是切换到其他provider，仅切换provider字段，保留其他默认值或清空敏感信息
    // 注意：这里我们简单地保留其他字段，实际可能需要根据provider类型重置特定字段
    llmSettings.value.provider = provider
    // 可选：为了用户体验，如果之前没保存过这个provider的配置，可能需要清空Key等
    // 但由于后端只存一份Active配置，我们无法获取"Inactive Provider"的历史配置
    // 所以这里的行为是：在此次编辑会话中切换provider，暂时保留表单值，或者重置为空
    if (provider !== currentLLM.value.provider) {
       llmSettings.value.api_key = ''
       llmSettings.value.base_url = ''
       llmSettings.value.model = ''
    }
  }
  llmView.value = 'config'
}

const openSearchConfig = (provider: string) => {
  if (provider === currentSearch.value.provider) {
    searchSettings.value = { ...currentSearch.value }
  } else {
    searchSettings.value.provider = provider
    if (provider !== currentSearch.value.provider) {
      searchSettings.value.tavily_key = ''
    }
  }
  searchView.value = 'config'
}

const openVectorConfig = (provider: string) => {
  if (provider === currentVector.value.provider) {
    vectorSettings.value = { ...currentVector.value }
  } else {
    vectorSettings.value.provider = provider
    if (provider !== currentVector.value.provider) {
       vectorSettings.value.api_key = ''
       vectorSettings.value.api_base_url = ''
    }
  }
  vectorView.value = 'config'
}

const openVisualConfig = (provider: string) => {
  if (provider === currentVisual.value.provider) {
    visualSettings.value = { ...currentVisual.value }
  } else {
    visualSettings.value.provider = provider
    if (provider !== currentVisual.value.provider) {
       visualSettings.value.api_key = ''
       // Keep default URL if switching providers or reset? 
       // For simplicity, let's keep the existing logic or reset if needed.
    }
  }
  visualView.value = 'config'
}

// 辅助函数：获取图标组件
const getIconComponent = (iconName: string) => {
  const icons: Record<string, any> = {
    'Delete': Delete,
    'Refresh': Refresh,
    'Cpu': Cpu,
    'Search': Search,
    'Connection': Connection,
    'Monitor': Monitor,
    'Setting': Setting
  }
  return icons[iconName] || Connection
}

// 测试连接
const testLLMConnection = async () => {
  llmTesting.value = true
  try {
    const result = await testLLM(llmSettings.value)
    if (result.success) {
      ElMessage.success(result.message)
    } else {
      ElMessage.error(result.message)
    }
  } catch (error: any) {
    ElMessage.error('测试LLM连接失败: ' + (error.message || '未知错误'))
  } finally {
    llmTesting.value = false
  }
}

const testSearchConnection = async () => {
  searchTesting.value = true
  try {
    const result = await testSearch({
      provider: searchSettings.value.provider,
      searxng_url: searchSettings.value.searxng_url,
      tavily_key: searchSettings.value.tavily_key
    })
    if (result.success) {
      ElMessage.success(result.message)
    } else {
      ElMessage.error(result.message)
    }
  } catch (error: any) {
    ElMessage.error('测试搜索引擎连接失败: ' + (error.message || '未知错误'))
  } finally {
    searchTesting.value = false
  }
}

const testVectorConnection = async () => {
  vectorTesting.value = true
  try {
    const result = await testVector({
      enabled: vectorSettings.value.enabled,
      provider: vectorSettings.value.provider,
      xinference_url: vectorSettings.value.xinference_url,
      embedding_model: vectorSettings.value.embedding_model,
      rerank_model: vectorSettings.value.rerank_model,
      api_key: vectorSettings.value.api_key,
      api_base_url: vectorSettings.value.api_base_url
    })
    if (result.success) {
      ElMessage.success(result.message)
    } else {
      ElMessage.error(result.message)
    }
  } catch (error: any) {
    ElMessage.error('测试向量检索连接失败: ' + (error.message || '未知错误'))
  } finally {
    vectorTesting.value = false
  }
}

const testVisualConnection = async () => {
  visualTesting.value = true
  try {
    const result = await testVisual(visualSettings.value)
    if (result.success) {
      ElMessage.success(result.message)
    } else {
      ElMessage.error(result.message)
    }
  } catch (error: any) {
    ElMessage.error('测试视觉模型连接失败: ' + (error.message || '未知错误'))
  } finally {
    visualTesting.value = false
  }
}

const handleClearCache = async () => {
  try {
    await ElMessageBox.confirm('确定要清空所有缓存吗？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('缓存已清空')
  } catch {
    // 用户取消
  }
}

const handleRestartServices = async () => {
  try {
    await ElMessageBox.confirm('确定要重启所有服务吗？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    ElMessage.success('服务重启命令已发送')
  } catch {
    // 用户取消
  }
}

onMounted(() => {
  loadLLMSettings()
  loadSearchSettings()
  loadVectorSettings()
  loadVisualSettings()
})
</script>

<style scoped lang="scss">
.settings-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;

  .page-header {
    margin-bottom: 32px;
    
    h2 {
      margin: 0 0 8px;
      font-size: 28px;
      color: #1a1a1a;
      font-weight: 500;
    }
    
    .subtitle {
      margin: 0;
      color: #666;
      font-size: 14px;
    }
  }

  .setting-card {
    height: 100%;
    margin-bottom: 24px;
    cursor: pointer;
    transition: all 0.3s ease;
    border: 1px solid #ebeef5;
    
    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 12px 24px rgba(0, 0, 0, 0.08);
      border-color: #dcdfe6;
    }
    
    .card-content {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      padding: 20px 0;
      
      .icon-wrapper {
        width: 64px;
        height: 64px;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 20px;
        transition: all 0.3s;
        
        .el-icon {
          font-size: 32px;
          color: white;
        }
        
        &.llm {
          background: linear-gradient(135deg, #4285f4, #2b76f0);
          box-shadow: 0 8px 16px rgba(66, 133, 244, 0.2);
        }
        
        &.visual {
          background: linear-gradient(135deg, #10b981, #059669);
          box-shadow: 0 8px 16px rgba(16, 185, 129, 0.2);
        }
        
        &.search {
           background: linear-gradient(135deg, #34a853, #2d9448);
           box-shadow: 0 8px 16px rgba(52, 168, 83, 0.2);
        }
        
        &.vector {
           background: linear-gradient(135deg, #fbbc04, #e5ab03);
           box-shadow: 0 8px 16px rgba(251, 188, 4, 0.2);
        }
        
        &.system {
           background: linear-gradient(135deg, #ea4335, #d93025);
           box-shadow: 0 8px 16px rgba(234, 67, 53, 0.2);
        }
      }
      
      .info {
        margin-bottom: 20px;
        
        h3 {
          margin: 0 0 8px;
          font-size: 18px;
          color: #303133;
        }
        
        p {
          margin: 0;
          color: #909399;
          font-size: 13px;
          line-height: 1.5;
        }
      }
      
      .status {
        display: flex;
        align-items: center;
        gap: 8px;
        background: #f5f7fa;
        padding: 6px 16px;
        border-radius: 16px;
        
        .provider-name {
          font-size: 13px;
          color: #606266;
          font-weight: 500;
        }
      }
    }
  }

  .dialog-footer {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .flex-grow {
      flex-grow: 1;
    }
  }
  
  .maintenance-actions {
    margin-top: 24px;
    padding-top: 16px;
    border-top: 1px solid #ebeef5;
    
    h3 {
      font-size: 15px;
      margin: 0 0 16px;
      color: #303133;
    }
    
    .actions {
      display: flex;
      gap: 16px;
    }
  }

  .white-blue-btn {
    background-color: #fff;
    color: #409eff;
    border: 1px solid #409eff;
    
    &:hover {
      background-color: #ecf5ff;
      color: #409eff;
      border-color: #409eff;
    }
  }

  .provider-list {
    .list-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      font-size: 14px;
      color: #606266;
    }

    .provider-grid {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .provider-card {
      display: flex;
      align-items: center;
      padding: 16px;
      border: 1px solid #ebeef5;
      border-radius: 8px;
      cursor: pointer;
      background-color: #fafafa;
      transition: all 0.2s;

      &:hover {
        border-color: #c0c4cc;
        background-color: #f4f6f8;
      }

      &.active {
        border-color: #409eff;
        background-color: #ecf5ff;
        
        .card-icon {
          color: #409eff;
          background-color: #fff;
        }
      }

      .card-icon {
        width: 48px;
        height: 48px;
        border-radius: 8px;
        background-color: #fff;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        color: #909399;
        margin-right: 16px;
        border: 1px solid #ebeef5;
      }

      .card-info {
        flex: 1;
        
        .name-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 4px;
          
          h4 {
            margin: 0;
            font-size: 16px;
            color: #303133;
          }
        }

        p {
          margin: 0;
          font-size: 13px;
          color: #909399;
        }
      }
    }
  }

  .config-view {
    .view-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid #ebeef5;

      h3 {
        margin: 0;
        font-size: 18px;
        color: #303133;
      }
    }
  }
}
</style>
