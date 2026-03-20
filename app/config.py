"""
应用配置模块
使用pydantic-settings管理环境变量
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra='ignore'  # 忽略额外的环境变量
    )
    
    # 数据库配置
    database_url: str = "postgresql://postgres:password@localhost:5432/campus_knowledge"
    
    # Redis配置
    redis_url: str = "redis://localhost:6379/0"
    redis_host: str = "localhost"
    redis_port: int = 6379
    
    # Qdrant配置
    qdrant_host: str = "localhost"
    qdrant_port: int = 16333  # Docker映射端口 16333:6333
    qdrant_collection_name: str = "policy_documents"
    
    # API配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = True
    
    # OpenAI配置
    openai_api_key: str = ""
    openai_model: str = "gpt-3.5-turbo"
    
    # 搜索引擎配置
    google_search_api_key: Optional[str] = None
    google_search_engine_id: Optional[str] = None
    
    # Celery配置
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # 应用配置
    app_name: str = "Campus Knowledge Agent"
    app_version: str = "0.1.0"
    debug: bool = True
    
    # 爬虫配置
    crawler_max_concurrent: int = 5
    crawler_request_delay: int = 1
    crawler_timeout: int = 30
    
    # 检索配置
    retrieval_top_k: int = 5
    retrieval_min_score: float = 0.5
    relevance_threshold: float = 0.5  # Query Agent相关度阈值
    
    # Xinference配置
    xinference_base_url: str = "http://localhost:9997"
    xinference_embedding_model: str = "bge-large-zh-v1.5"
    xinference_rerank_model: str = "bge-reranker-large"
    xinference_llm_model: str = "qwen2-instruct"
    xinference_api_key: Optional[str] = None
    
    # 向量检索配置
    vector_search_enabled: bool = True
    vector_top_k: int = 20  # 向量检索初筛数量
    rerank_top_k: int = 5   # rerank后返回数量
    
    # LLM配置
    llm_provider: str = "openai"  # openai, ollama, xinference, custom
    llm_enabled: bool = True  # 是否启用LLM生成答案
    llm_temperature: float = 0.7
    llm_max_tokens: Optional[int] = 1000
    
    # OpenAI配置
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_key: str = ""
    openai_model: str = "gpt-3.5-turbo"
    
    # Ollama配置
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"
    
    # Playwright配置
    playwright_timeout: int = 30000
    playwright_max_instances: int = 3
    
    # 网络搜索配置
    web_search_provider: str = "searxng"  # searxng, tavily
    web_search_enabled: bool = True
    web_search_max_results: int = 10
    
    # SearXNG配置
    searxng_base_url: str = "http://localhost:8080"
    searxng_language: str = "zh"
    
    # Tavily配置
    tavily_api_key: Optional[str] = None
    tavily_search_depth: str = "basic"  # basic, advanced
    
    # OCR配置
    ocr_enabled: bool = True
    ocr_engine: str = "paddleocr"  # paddleocr, tesseract, cloud
    ocr_text_threshold: int = 20  # Min chars in desc to trigger OCR
    ocr_max_images: int = 3  # Max images to process per post
    ocr_timeout: float = 30.0  # Timeout per image in seconds
    ocr_cache_enabled: bool = True
    ocr_cache_expiration_days: int = 30


# 全局配置实例
settings = Settings()
