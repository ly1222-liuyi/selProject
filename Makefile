.PHONY: help install dev test lint format clean docker-up docker-down deploy test-deploy

help:
	@echo "Campus Knowledge Agent - 开发命令"
	@echo ""
	@echo "make install       - 安装依赖"
	@echo "make dev           - 启动开发服务器"
	@echo "make test          - 运行测试"
	@echo "make lint          - 代码检查"
	@echo "make format        - 格式化代码"
	@echo "make docker-up     - 启动Docker服务"
	@echo "make docker-down   - 停止Docker服务"
	@echo "make deploy        - 完整部署（Docker + FastAPI）"
	@echo "make test-deploy   - 测试部署"
	@echo "make clean         - 清理临时文件"

install:
	pip install -r requirements.txt

dev:
	python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -v

test-cov:
	pytest --cov=app --cov-report=html --cov-report=term

lint:
	ruff check app/ tests/

format:
	black app/ tests/
	ruff check --fix app/ tests/

docker-up:
	docker-compose up -d
	@echo "等待服务启动..."
	@timeout /t 10 /nobreak > nul
	docker-compose ps

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

deploy: docker-up
	@echo "启动FastAPI应用..."
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

test-deploy:
	python test_deployment.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/
