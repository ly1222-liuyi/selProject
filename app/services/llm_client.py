"""
LLM客户端服务
支持多种LLM API接口格式（OpenAI、Ollama、Xinference等）
需求: 3.2, 3.4
"""

import logging
from typing import List, Dict, Any, Optional, Literal
from enum import Enum
import httpx

from sqlalchemy.orm import Session
from app.config import settings
from app.models.system_config import SystemConfig


logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """LLM提供商枚举"""
    OPENAI = "openai"
    OLLAMA = "ollama"
    XINFERENCE = "xinference"
    CUSTOM = "custom"


class Message:
    """聊天消息"""
    
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
    
    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}


class LLMClient:
    """
    统一的LLM客户端
    支持多种API接口格式
    """
    
    def __init__(
        self,
        provider: LLMProvider = LLMProvider.OPENAI,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: float = 60.0
    ):
        """
        初始化LLM客户端
        
        Args:
            provider: LLM提供商
            base_url: API基础URL
            api_key: API密钥
            model: 模型名称
            timeout: 请求超时时间
        """
        self.provider = provider
        self.model = model or self._get_default_model()
        self.timeout = timeout
        
        # 根据provider设置默认base_url
        if base_url:
            self.base_url = base_url
        else:
            self.base_url = self._get_default_base_url()
        
        # 设置API密钥
        self.api_key = api_key or self._get_default_api_key()
        
        # 创建HTTP客户端
        headers = self._build_headers()
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=self.timeout
        )
    
    def _get_default_model(self) -> str:
        """获取默认模型名称"""
        if self.provider == LLMProvider.OPENAI:
            return settings.openai_model
        elif self.provider == LLMProvider.OLLAMA:
            return settings.ollama_model
        elif self.provider == LLMProvider.XINFERENCE:
            return settings.xinference_llm_model
        return "gpt-3.5-turbo"
    
    def _get_default_base_url(self) -> str:
        """获取默认API基础URL"""
        if self.provider == LLMProvider.OPENAI:
            return settings.openai_base_url
        elif self.provider == LLMProvider.OLLAMA:
            return settings.ollama_base_url
        elif self.provider == LLMProvider.XINFERENCE:
            return settings.xinference_base_url
        return "https://api.openai.com/v1"
    
    def _get_default_api_key(self) -> Optional[str]:
        """获取默认API密钥"""
        if self.provider == LLMProvider.OPENAI:
            return settings.openai_api_key
        elif self.provider == LLMProvider.XINFERENCE:
            return settings.xinference_api_key
        # Ollama通常不需要API密钥
        return None
    
    def _build_headers(self) -> Dict[str, str]:
        """构建HTTP请求头"""
        headers = {
            "Content-Type": "application/json"
        }
        
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        return headers
    
    async def chat_completion(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> str:
        """
        聊天补全
        
        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
            stream: 是否流式输出
            
        Returns:
            str: 生成的回复
        """
        try:
            # 构建请求体
            request_body = self._build_chat_request(
                messages, temperature, max_tokens, stream
            )
            
            # 发送请求
            endpoint = self._get_chat_endpoint()
            response = await self.client.post(endpoint, json=request_body)
            response.raise_for_status()
            
            # 解析响应
            data = response.json()
            return self._parse_chat_response(data)
            
        except httpx.HTTPStatusError as e:
            logger.error(f"LLM API请求失败: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"LLM调用失败: {e}")
            raise
    
    def _get_chat_endpoint(self) -> str:
        """获取聊天补全端点"""
        if self.provider == LLMProvider.OLLAMA:
            return "/api/chat"
        else:
            # OpenAI和Xinference使用相同的端点
            return "/chat/completions"
    
    def _build_chat_request(
        self,
        messages: List[Message],
        temperature: float,
        max_tokens: Optional[int],
        stream: bool
    ) -> Dict[str, Any]:
        """构建聊天请求体"""
        request_body = {
            "model": self.model,
            "messages": [msg.to_dict() for msg in messages],
            "temperature": temperature,
            "stream": stream
        }
        
        if max_tokens:
            request_body["max_tokens"] = max_tokens
        
        return request_body
    
    def _parse_chat_response(self, data: Dict[str, Any]) -> str:
        """解析聊天响应"""
        if self.provider == LLMProvider.OLLAMA:
            # Ollama响应格式
            return data.get("message", {}).get("content", "")
        else:
            # OpenAI和Xinference响应格式
            return data.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    async def generate_answer(
        self,
        query: str,
        context: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        基于上下文生成答案
        
        Args:
            query: 用户查询
            context: 上下文信息
            system_prompt: 系统提示词
            
        Returns:
            str: 生成的答案
        """
        # 默认系统提示词
        if not system_prompt:
            system_prompt = (
                "你是一个专业的校园知识问答助手。"
                "请根据提供的上下文信息，准确、简洁地回答用户的问题。"
                "如果上下文中没有相关信息，请明确说明。"
                "回答应该友好、专业，并包含必要的细节。"
            )
        
        # 构建用户消息
        user_message = f"问题：{query}\n\n上下文信息：\n{context}\n\n请根据上述信息回答问题。"
        
        # 构建消息列表
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_message)
        ]
        
        # 调用LLM
        return await self.chat_completion(messages, temperature=0.7)
    
    async def summarize_documents(
        self,
        documents: List[Dict[str, Any]],
        query: str
    ) -> str:
        """
        总结多个文档内容
        
        Args:
            documents: 文档列表
            query: 用户查询
            
        Returns:
            str: 总结内容
        """
        # 构建上下文
        context = ""
        for i, doc in enumerate(documents, 1):
            context += f"\n文档{i}：\n"
            context += f"标题：{doc.get('title', '未知')}\n"
            context += f"内容：{doc.get('snippet', doc.get('content', ''))}\n"
            context += f"来源：{doc.get('url', '未知')}\n"
        
        # 生成答案
        return await self.generate_answer(query, context)
    
    async def format_answer_with_sources(
        self,
        answer_content: str,
        sources: List[Dict[str, Any]]
    ) -> str:
        """
        格式化答案并添加来源信息
        
        Args:
            answer_content: 答案内容
            sources: 来源列表
            
        Returns:
            str: 格式化后的答案
        """
        system_prompt = (
            "你是一个专业的内容编辑助手。"
            "请将答案内容和来源信息整合成一个结构清晰、易读的回答。"
            "确保来源信息以合适的方式标注在答案中。"
        )
        
        # 构建来源信息
        sources_text = "\n来源信息：\n"
        for i, source in enumerate(sources, 1):
            sources_text += f"{i}. {source.get('title', '未知标题')}\n"
            sources_text += f"   链接：{source.get('url', '未知')}\n"
        
        user_message = f"答案内容：\n{answer_content}\n\n{sources_text}\n\n请整合以上信息，生成最终答案。"
        
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_message)
        ]
        
        return await self.chat_completion(messages, temperature=0.5)
    
    async def close(self):
        """关闭HTTP客户端"""
        await self.client.aclose()
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.close()


# 全局客户端实例（可选）
_llm_client: Optional[LLMClient] = None


async def get_llm_client(db: Optional[Session] = None) -> LLMClient:
    """
    获取全局LLM客户端实例，支持从数据库动态加载配置
    
    Args:
        db: 数据库会话，如果提供，则从数据库加载最新配置
        
    Returns:
        LLMClient: 客户端实例
    """
    global _llm_client
    
    # 如果提供了数据库会话，我们重新创建一个客户端以确保使用最新配置
    # 在生产环境中，可能需要更复杂的缓存/失效逻辑
    if db is not None:
        try:
            # 从数据库读取 LLM 配置
            configs = db.query(SystemConfig).filter(SystemConfig.category == 'llm').all()
            config_dict = {c.key: c.value for c in configs}
            
            if config_dict:
                provider_str = config_dict.get('provider', settings.llm_provider)
                provider = LLMProvider(provider_str)
                
                # 创建新客户端
                client = LLMClient(
                    provider=provider,
                    base_url=config_dict.get('base_url'),
                    api_key=config_dict.get('api_key'),
                    model=config_dict.get('model'),
                    timeout=float(config_dict.get('timeout', 60.0))
                )
                
                # 如果是全局实例请求，则更新全局实例
                _llm_client = client
                return _llm_client
        except Exception as e:
            logger.error(f"从数据库加载LLM配置失败，将使用默认值: {e}")

    # 如果没有提供 db 或数据库读取失败，且全局实例为空，则使用 settings 创建
    if _llm_client is None:
        provider = LLMProvider(settings.llm_provider)
        _llm_client = LLMClient(provider=provider)
    
    return _llm_client


async def close_llm_client():
    """关闭全局LLM客户端"""
    global _llm_client
    
    if _llm_client is not None:
        await _llm_client.close()
        _llm_client = None
