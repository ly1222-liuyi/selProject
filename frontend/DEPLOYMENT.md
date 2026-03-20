# 河北大学智脑后台 - 部署指南

## 开发环境部署

### 1. 前置要求

- Node.js >= 16
- npm >= 8
- 后端服务运行在 `http://localhost:8000`

### 2. 安装依赖

```bash
cd frontend
npm install
```

### 3. 启动开发服务器

**方式一：使用脚本（推荐）**

```powershell
.\start.ps1
```

**方式二：使用npm命令**

```bash
npm run dev
```

### 4. 访问系统

打开浏览器访问: http://localhost:3000

默认管理员账号（暂未实现登录）：
- 用户名: admin
- 密码: admin123

---

## 生产环境部署

### 1. 构建生产版本

```bash
npm run build
```

构建产物在 `dist` 目录。

### 2. 部署到 Nginx

#### 安装 Nginx

**Windows:**
下载 Nginx: http://nginx.org/en/download.html

**Linux:**
```bash
sudo apt-get install nginx
```

#### 配置 Nginx

创建配置文件 `/etc/nginx/sites-available/hebei-ai-admin`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /path/to/frontend/dist;
    index index.html;

    # 前端路由
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API代理
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/hebei-ai-admin /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3. 使用 Docker 部署

#### 创建 Dockerfile

```dockerfile
# 构建阶段
FROM node:16-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

#### 创建 nginx.conf

```nginx
server {
    listen 80;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://host.docker.internal:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 构建和运行

```bash
docker build -t hebei-ai-admin .
docker run -d -p 80:80 --name hebei-ai-admin hebei-ai-admin
```

### 4. 使用 Docker Compose

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    networks:
      - app-network

  backend:
    build: ./
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/campus_knowledge
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    networks:
      - app-network

  db:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=campus_knowledge
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    networks:
      - app-network

networks:
  app-network:
    driver: bridge

volumes:
  postgres_data:
```

启动所有服务：

```bash
docker-compose up -d
```

---

## 环境变量配置

### 开发环境

在 `vite.config.ts` 中配置：

```typescript
export default defineConfig({
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

### 生产环境

通过 Nginx 配置 API 代理，无需修改前端代码。

---

## 性能优化

### 1. 代码分割

Vite 自动进行代码分割，无需额外配置。

### 2. 资源压缩

在 `vite.config.ts` 中启用压缩：

```typescript
import viteCompression from 'vite-plugin-compression'

export default defineConfig({
  plugins: [
    vue(),
    viteCompression({
      algorithm: 'gzip',
      ext: '.gz'
    })
  ]
})
```

### 3. CDN加速

将 Element Plus 等大型库改为 CDN 引入：

```html
<!-- index.html -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/element-plus/dist/index.css">
<script src="https://cdn.jsdelivr.net/npm/vue@3/dist/vue.global.prod.js"></script>
<script src="https://cdn.jsdelivr.net/npm/element-plus"></script>
```

---

## 监控和日志

### 1. 前端错误监控

集成 Sentry:

```bash
npm install @sentry/vue
```

```typescript
// main.ts
import * as Sentry from "@sentry/vue"

Sentry.init({
  app,
  dsn: "your-sentry-dsn",
  integrations: [
    new Sentry.BrowserTracing(),
  ],
  tracesSampleRate: 1.0,
})
```

### 2. 访问日志

Nginx 访问日志位置：
- `/var/log/nginx/access.log`
- `/var/log/nginx/error.log`

---

## 故障排查

### 1. 白屏问题

- 检查浏览器控制台错误
- 确认静态资源路径正确
- 检查 Nginx 配置

### 2. API请求失败

- 确认后端服务运行正常
- 检查 Nginx 代理配置
- 查看浏览器 Network 面板

### 3. 路由404

- 确认 Nginx 配置了 `try_files`
- 检查前端路由配置

---

## 安全建议

1. **HTTPS**: 生产环境必须使用 HTTPS
2. **CSP**: 配置内容安全策略
3. **CORS**: 限制跨域请求来源
4. **认证**: 实现用户登录和权限控制
5. **XSS防护**: 使用 Vue 的自动转义
6. **CSRF防护**: 添加 CSRF Token

---

## 备份和恢复

### 备份

```bash
# 备份构建产物
tar -czf dist-backup-$(date +%Y%m%d).tar.gz dist/

# 备份配置文件
cp nginx.conf nginx.conf.backup
```

### 恢复

```bash
# 恢复构建产物
tar -xzf dist-backup-20240115.tar.gz

# 恢复配置
cp nginx.conf.backup nginx.conf
sudo systemctl reload nginx
```

---

## 更新流程

1. 拉取最新代码
2. 安装新依赖: `npm install`
3. 构建: `npm run build`
4. 备份当前版本
5. 部署新版本
6. 测试功能
7. 如有问题，回滚到备份版本

---

## 联系支持

如有问题，请联系：
- 技术支持: support@hebei.edu.cn
- 文档: http://docs.hebei.edu.cn
