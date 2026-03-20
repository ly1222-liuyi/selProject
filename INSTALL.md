# 安装指南

## 快速安装

### 1. 检查环境

```bash
python setup.py
```

应该看到所有检查通过。

### 2. 安装Python依赖

选择以下方式之一：

#### 使用pip（推荐）

```bash
pip install -r requirements.txt
```

#### 使用Poetry

```bash
# 安装Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 安装依赖
poetry install
```

### 3. 配置环境变量

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

编辑`.env`文件，至少需要配置：
- `OPENAI_API_KEY`: OpenAI API密钥（必需）

### 4. 启动Docker服务

```bash
docker compose up -d
```

等待服务启动（约10-30秒），然后检查状态：

```bash
docker compose ps
```

应该看到三个服务都在运行：
- postgres
- redis  
- qdrant

### 5. 验证安装

```bash
python verify_setup.py
```

应该看到所有模块导入成功。

### 6. 运行应用

```bash
# 直接运行
python -m app.main

# 或使用uvicorn
uvicorn app.main:app --reload
```

### 7. 访问API

打开浏览器访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## 故障排除

### Docker服务无法启动

1. 确保Docker Desktop正在运行
2. 检查端口是否被占用（5432, 6379, 6333）
3. 查看日志：`docker compose logs`

### 依赖安装失败

1. 确保Python版本 >= 3.11
2. 升级pip：`python -m pip install --upgrade pip`
3. 如果某个包安装失败，尝试单独安装

### 模块导入失败

1. 确保在项目根目录运行
2. 确保依赖已安装
3. 检查Python路径：`python -c "import sys; print(sys.path)"`

### 数据库连接失败

1. 确保Docker服务正在运行
2. 检查`.env`文件中的数据库配置
3. 测试连接：`docker exec -it campus-knowledge-postgres psql -U postgres`

## 下一步

安装完成后，可以开始执行后续任务：

1. 查看任务列表：`.kiro/specs/campus-knowledge-agent/tasks.md`
2. 下一个任务：任务2 - 实现知识库平台核心功能
