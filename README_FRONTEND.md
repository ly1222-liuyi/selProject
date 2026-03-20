# 河北大学智脑后台 - 前端系统

## 🎉 项目简介

河北大学智脑后台是一个现代化的管理系统，提供智能问答、知识库管理、爬虫管理、监控中心等功能。

**技术栈**: Vue 3 + TypeScript + Element Plus + ECharts + Vite

---

## ✨ 功能特性

### 1. 📊 仪表盘
- 系统统计概览（查询数、文档数、爬虫任务、告警数）
- 查询趋势图表（7天数据）
- 检索方式分布饼图
- 最近查询列表

### 2. 💬 智能问答
- 实时问答测试
- 三层检索策略展示（知识库 → 网络搜索 → Playwright）
- 答案来源追溯
- 置信度显示
- 查询历史记录

### 3. 📚 知识库管理
- 文档检索（支持向量检索和Rerank）
- 批量索引管理
- 文档详情查看
- 相关度评分可视化

### 4. 🕷️ 爬虫管理
- 爬虫任务列表
- 手动触发单个/所有任务
- 任务状态监控
- 运行历史查看

### 5. 📈 监控中心
- 实时告警监控
- 告警处理（解决/查看详情）
- Prometheus指标展示
- 系统健康状态

### 6. 📝 日志查询
- 多维度日志筛选（类型、级别、时间）
- 日志详情展开
- 日志导出功能

### 7. ⚙️ 系统设置
- LLM配置（OpenAI/Ollama/Xinference）
- 搜索引擎配置（SearXNG/Tavily）
- 向量检索配置
- 系统信息查看

---

## 🚀 快速开始

### 前置要求

- Node.js >= 16
- npm >= 8
- 后端服务运行在 `http://localhost:8000`

### 安装依赖

```bash
cd frontend
npm install
```

### 启动开发服务器

**方式一：使用脚本（推荐）**

```powershell
.\start.ps1
```

**方式二：使用npm命令**

```bash
npm run dev
```

### 访问系统

打开浏览器访问: **http://localhost:3000**

---

## 📦 项目结构

```
frontend/
├── src/
│   ├── api/              # API接口层
│   │   ├── request.ts    # Axios封装
│   │   ├── query.ts      # 查询API
│   │   ├── crawler.ts    # 爬虫API
│   │   └── monitoring.ts # 监控API
│   ├── layout/           # 布局组件
│   │   └── index.vue     # 主布局
│   ├── router/           # 路由配置
│   ├── styles/           # 全局样式
│   ├── views/            # 页面组件
│   │   ├── dashboard/    # 仪表盘
│   │   ├── query/        # 智能问答
│   │   ├── knowledge/    # 知识库管理
│   │   ├── crawler/      # 爬虫管理
│   │   ├── monitoring/   # 监控中心
│   │   ├── logs/         # 日志查询
│   │   └── settings/     # 系统设置
│   ├── App.vue           # 根组件
│   └── main.ts           # 入口文件
├── package.json          # 依赖配置
├── vite.config.ts        # Vite配置
└── README.md             # 项目说明
```

---

## 🎨 界面预览

### 主布局
- **侧边栏**: 深色主题，带图标菜单
- **顶栏**: 面包屑导航、告警徽章、用户信息
- **内容区**: 白色背景，卡片式布局

### 配色方案
- 🔵 主色: `#1890ff`
- 🟢 成功: `#52c41a`
- 🟠 警告: `#faad14`
- 🔴 危险: `#f5222d`

---

## 🔧 开发指南

### 添加新页面

1. 在 `src/views/` 下创建新目录和组件
2. 在 `src/router/index.ts` 中添加路由
3. 侧边栏会自动显示新菜单项

### 添加新API

1. 在 `src/api/` 下创建新文件或在现有文件中添加
2. 定义TypeScript接口
3. 使用封装的 `request` 方法

### 使用图标

Element Plus 图标已全局注册，直接使用：

```vue
<el-icon><Search /></el-icon>
```

---

## 📖 API文档

开发环境下，所有 `/api` 请求会被代理到 `http://localhost:8000`。

详细API文档请访问: http://localhost:8000/docs

---

## 🛠️ 构建部署

### 构建生产版本

```bash
npm run build
```

构建产物在 `dist` 目录。

### 预览生产构建

```bash
npm run preview
```

### 部署到Nginx

详见 `DEPLOYMENT.md`

---

## 📚 相关文档

- [前端完整设置指南](../FRONTEND_SETUP.md)
- [前端完成总结](../FRONTEND_COMPLETE.md)
- [系统完成总结](../SYSTEM_COMPLETE.md)
- [部署指南](DEPLOYMENT.md)
- [API使用文档](../API_USAGE.md)

---

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 开启 Pull Request

---

## 📄 许可证

MIT License

---

## 📞 联系方式

- 项目负责人: 河北大学信息技术中心
- 技术支持: support@hebei.edu.cn
- 问题反馈: GitHub Issues

---

**开发完成时间**: 2024-12-30  
**版本**: v1.0.0  
**开发者**: Kiro AI Assistant
