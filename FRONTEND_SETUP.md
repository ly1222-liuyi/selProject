# 河北大学智脑后台 - 前端部署完整指南

## 项目概述

河北大学智脑后台是一个现代化的管理系统，提供智能问答、知识库管理、爬虫管理、监控中心等功能。

**技术栈:**
- 前端: Vue 3 + TypeScript + Element Plus + Vite
- 后端: Python FastAPI
- 数据库: PostgreSQL + Redis + Qdrant

---

## 快速开始

### 1. 确保后端服务运行

在启动前端之前，确保后端服务已经启动并运行在 `http://localhost:8000`。

```powershell
# 在项目根目录
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. 安装前端依赖

```powershell
cd frontend
npm install
```

### 3. 启动前端开发服务器

**方式一：使用启动脚本（推荐）**

```powershell
.\start.ps1
```

**方式二：使用npm命令**

```powershell
npm run dev
```

### 4. 访问系统

打开浏览器访问: **http://localhost:3000**

---

## 功能模块说明

### 1. 仪表盘 (Dashboard)
- **路径**: `/dashboard`
- **功能**:
  - 系统统计概览（总查询数、知识库文档数、活跃爬虫、活跃告警）
  - 查询趋势图表（7天数据）
  - 检索方式分布饼图
  - 最近查询列表

### 2. 智能问答 (Query)
- **路径**: `/query`
- **功能**:
  - 实时问答测试
  - 支持三层检索策略：
    1. 知识库检索（向量检索 + Rerank）
    2. 网络搜索（SearXNG/Tavily）
    3. Playwright实时操作
  - 答案来源追溯
  - 置信度显示
  - 查询历史记录

**API端点**: `POST /api/query/answer`

### 3. 知识库管理 (Knowledge)
- **路径**: `/knowledge`
- **功能**:
  - 文档检索（支持向量检索和Rerank重排序）
  - 批量索引管理
  - 文档详情查看
  - 相关度评分可视化

**API端点**: 
- `POST /api/retrieval/search` - 文档检索
- `POST /api/retrieval/batch-index` - 批量索引

### 4. 爬虫管理 (Crawler)
- **路径**: `/crawler`
- **功能**:
  - 爬虫任务列表
  - 手动触发单个任务
  - 批量触发所有活跃任务
  - 任务状态监控
  - 运行历史查看

**API端点**:
- `GET /api/crawler/tasks` - 获取任务列表
- `POST /api/crawler/tasks/{task_id}/trigger` - 触发单个任务
- `POST /api/crawler/tasks/trigger-all` - 触发所有任务

### 5. 监控中心 (Monitoring)
- **路径**: `/monitoring`
- **功能**:
  - 实时告警监控
  - 告警处理（解决/查看详情）
  - Prometheus指标展示
  - 系统健康状态

**API端点**:
- `GET /api/monitoring/alerts` - 获取告警列表
- `POST /api/monitoring/alerts/{alert_id}/resolve` - 解决告警
- `GET /api/monitoring/metrics` - 获取指标

### 6. 日志查询 (Logs)
- **路径**: `/logs`
- **功能**:
  - 多维度日志筛选（类型、级别、时间）
  - 日志详情展开
  - 日志导出功能

**API端点**: `GET /api/monitoring/logs`

### 7. 系统设置 (Settings)
- **路径**: `/settings`
- **功能**:
  - LLM配置（OpenAI/Ollama/Xinference）
  - 搜索引擎配置（SearXNG/Tavily）
  - 向量检索配置（Xinference Embedding/Rerank）
  - 系统信息查看

---

## 项目结构

```
frontend/
├── public/                 # 静态资源
├── src/
│   ├── api/               # API接口层
│   │   ├── request.ts     # Axios封装（拦截器、错误处理）
│   │   ├── query.ts       # 查询相关API
│   │   ├── crawler.ts     # 爬虫相关API
│   │   └── monitoring.ts  # 监控相关API
│   ├── layout/            # 布局组件
│   │   └── index.vue      # 主布局（侧边栏、顶栏、内容区）
│   ├── router/            # 路由配置
│   │   └── index.ts       # Vue Router配置
│   ├── styles/            # 全局样式
│   │   └── index.scss     # 全局样式、滚动条、动画
│   ├── views/             # 页面组件
│   │   ├── dashboard/     # 仪表盘
│   │   ├── query/         # 智能问答
│   │   ├── knowledge/     # 知识库管理
│   │   ├── crawler/       # 爬虫管理
│   │   ├── monitoring/    # 监控中心
│   │   ├── logs/          # 日志查询
│   │   └── settings/      # 系统设置
│   ├── App.vue            # 根组件
│   └── main.ts            # 入口文件
├── index.html             # HTML模板
├── package.json           # 依赖配置
├── tsconfig.json          # TypeScript配置
├── vite.config.ts         # Vite配置（代理、别名）
├── start.ps1              # Windows启动脚本
├── README.md              # 项目说明
├── DEPLOYMENT.md          # 部署指南
└── .gitignore             # Git忽略文件
```

---

## 开发指南

### 1. 添加新页面

1. 在 `src/views/` 下创建新目录和组件
2. 在 `src/router/index.ts` 中添加路由
3. 在布局侧边栏中会自动显示

示例：

```typescript
// src/router/index.ts
{
  path: 'new-page',
  name: 'NewPage',
  component: () => import('@/views/new-page/index.vue'),
  meta: { title: '新页面', icon: 'Document' }
}
```

### 2. 添加新API

1. 在 `src/api/` 下创建新文件或在现有文件中添加
2. 定义TypeScript接口
3. 使用封装的 `request` 方法

示例：

```typescript
// src/api/example.ts
import request from './request'

export interface ExampleRequest {
  name: string
}

export const getExample = (data: ExampleRequest) => {
  return request.post('/example', data)
}
```

### 3. 使用图标

Element Plus 图标已全局注册，直接使用：

```vue
<el-icon><Search /></el-icon>
```

可用图标: https://element-plus.org/zh-CN/component/icon.html

### 4. 样式规范

- 使用 SCSS 编写样式
- 组件样式使用 `scoped`
- 全局样式放在 `src/styles/index.scss`

---

## API代理配置

开发环境下，所有 `/api` 请求会被代理到后端服务。

配置位置: `vite.config.ts`

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

---

## 常见问题

### 1. 端口被占用

修改 `vite.config.ts` 中的端口：

```typescript
server: {
  port: 3001  // 改为其他端口
}
```

### 2. API请求失败

**检查清单:**
- [ ] 后端服务是否运行在 `http://localhost:8000`
- [ ] 浏览器控制台是否有CORS错误
- [ ] 网络面板中请求状态码
- [ ] 后端日志是否有错误

### 3. 依赖安装失败

**解决方案:**

```powershell
# 清除缓存
npm cache clean --force

# 删除 node_modules
Remove-Item -Recurse -Force node_modules

# 重新安装
npm install
```

### 4. 构建失败

**检查:**
- TypeScript类型错误
- 导入路径是否正确
- 是否有未使用的变量

### 5. 样式不生效

**检查:**
- Element Plus样式是否正确导入
- SCSS是否正确编译
- 浏览器缓存（Ctrl+F5强制刷新）

---

## 性能优化建议

### 1. 路由懒加载

已配置，所有页面组件都使用动态导入：

```typescript
component: () => import('@/views/dashboard/index.vue')
```

### 2. 图表按需加载

ECharts 使用按需导入：

```typescript
import * as echarts from 'echarts/core'
import { LineChart } from 'echarts/charts'
import { GridComponent } from 'echarts/components'

echarts.use([LineChart, GridComponent])
```

### 3. 图片优化

- 使用 WebP 格式
- 压缩图片大小
- 使用 CDN

### 4. 代码分割

Vite 自动进行代码分割，无需额外配置。

---

## 生产环境部署

详见 `frontend/DEPLOYMENT.md`

**快速部署:**

```bash
# 构建
npm run build

# 使用 Nginx 部署
# 将 dist 目录内容复制到 Nginx 根目录
```

---

## 开发工具推荐

### VS Code 插件

- **Volar**: Vue 3 语法支持
- **TypeScript Vue Plugin**: TypeScript支持
- **ESLint**: 代码检查
- **Prettier**: 代码格式化
- **SCSS IntelliSense**: SCSS智能提示

### 浏览器插件

- **Vue.js devtools**: Vue调试工具
- **React Developer Tools**: 组件树查看

---

## 测试

### 单元测试（待实现）

```bash
npm run test
```

### E2E测试（待实现）

```bash
npm run test:e2e
```

---

## 更新日志

### v1.0.0 (2024-01-15)

**功能:**
- ✅ 仪表盘统计和图表
- ✅ 智能问答测试
- ✅ 知识库管理
- ✅ 爬虫管理
- ✅ 监控中心
- ✅ 日志查询
- ✅ 系统设置

**技术:**
- ✅ Vue 3 + TypeScript
- ✅ Element Plus UI
- ✅ ECharts 图表
- ✅ Axios 请求封装
- ✅ Vue Router 路由
- ✅ Vite 构建工具

---

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 许可证

MIT License

---

## 联系方式

- 项目负责人: 河北大学信息技术中心
- 技术支持: support@hebei.edu.cn
- 文档地址: http://docs.hebei.edu.cn
- 问题反馈: https://github.com/hebei-university/ai-admin/issues

---

## 致谢

感谢以下开源项目：

- [Vue.js](https://vuejs.org/)
- [Element Plus](https://element-plus.org/)
- [ECharts](https://echarts.apache.org/)
- [Vite](https://vitejs.dev/)
- [TypeScript](https://www.typescriptlang.org/)
