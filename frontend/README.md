# 河北大学智脑后台管理系统

基于 Vue 3 + TypeScript + Element Plus 的现代化管理后台。

## 功能特性

### 1. 仪表盘
- 系统统计概览（查询数、文档数、爬虫任务、告警数）
- 查询趋势图表
- 检索方式分布图表
- 最近查询列表

### 2. 智能问答
- 实时问答测试
- 多层检索策略展示（知识库 → 网络搜索 → Playwright）
- 答案来源追溯
- 置信度显示
- 查询历史记录

### 3. 知识库管理
- 文档检索（支持向量检索和Rerank）
- 批量索引管理
- 文档详情查看
- 相关度评分可视化

### 4. 爬虫管理
- 爬虫任务列表
- 手动触发单个/所有任务
- 任务状态监控
- 运行历史查看

### 5. 监控中心
- 实时告警监控
- 告警处理（解决/查看详情）
- Prometheus指标展示
- 系统健康状态

### 6. 日志查询
- 多维度日志筛选（类型、级别、时间）
- 日志详情展开
- 日志导出功能

### 7. 系统设置
- LLM配置（OpenAI/Ollama/Xinference）
- 搜索引擎配置（SearXNG/Tavily）
- 向量检索配置
- 系统信息查看

## 技术栈

- **框架**: Vue 3 (Composition API)
- **语言**: TypeScript
- **UI库**: Element Plus
- **图表**: ECharts
- **路由**: Vue Router
- **状态管理**: Pinia
- **HTTP客户端**: Axios
- **构建工具**: Vite

## 快速开始

### 安装依赖

```bash
cd frontend
npm install
```

### 开发模式

```bash
npm run dev
```

访问 http://localhost:3000

### 生产构建

```bash
npm run build
```

构建产物在 `dist` 目录。

### 预览生产构建

```bash
npm run preview
```

## 项目结构

```
frontend/
├── public/              # 静态资源
├── src/
│   ├── api/            # API接口
│   │   ├── request.ts  # Axios封装
│   │   ├── query.ts    # 查询相关API
│   │   ├── crawler.ts  # 爬虫相关API
│   │   └── monitoring.ts # 监控相关API
│   ├── layout/         # 布局组件
│   │   └── index.vue   # 主布局
│   ├── router/         # 路由配置
│   │   └── index.ts
│   ├── styles/         # 全局样式
│   │   └── index.scss
│   ├── views/          # 页面组件
│   │   ├── dashboard/  # 仪表盘
│   │   ├── query/      # 智能问答
│   │   ├── knowledge/  # 知识库管理
│   │   ├── crawler/    # 爬虫管理
│   │   ├── monitoring/ # 监控中心
│   │   ├── logs/       # 日志查询
│   │   └── settings/   # 系统设置
│   ├── App.vue         # 根组件
│   └── main.ts         # 入口文件
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

## API代理配置

开发环境下，所有 `/api` 请求会被代理到 `http://localhost:8000`。

如需修改后端地址，编辑 `vite.config.ts`:

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://your-backend-url',
      changeOrigin: true
    }
  }
}
```

## 环境要求

- Node.js >= 16
- npm >= 8

## 浏览器支持

- Chrome >= 87
- Firefox >= 78
- Safari >= 14
- Edge >= 88

## 开发建议

1. 使用 VS Code + Volar 插件获得最佳开发体验
2. 启用 TypeScript 严格模式
3. 遵循 Vue 3 Composition API 最佳实践
4. 使用 ESLint 保持代码风格一致

## 常见问题

### 1. 端口冲突

如果 3000 端口被占用，可以修改 `vite.config.ts` 中的端口：

```typescript
server: {
  port: 3001
}
```

### 2. API请求失败

确保后端服务已启动并运行在 `http://localhost:8000`。

### 3. 样式问题

确保已正确导入 Element Plus 样式：

```typescript
import 'element-plus/dist/index.css'
```

## License

MIT
