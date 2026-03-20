"""
系统设置API
需求: 系统设置模块

提供系统设置的获取和保存API，包括：
- LLM配置
- 搜索引擎配置
- 向量检索配置
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.system_config import SystemConfig, get_china_now


router = APIRouter(prefix="/api/settings", tags=["settings"])


# ==================== 请求/响应模型 ====================

class LLMSettingsRequest(BaseModel):
    """LLM配置请求"""
    provider: str = Field("openai", description="LLM提供商")
    enabled: bool = Field(True, description="是否启用LLM")
    temperature: float = Field(0.7, description="温度参数", ge=0, le=1)
    max_tokens: int = Field(1000, description="最大Token数", ge=100, le=4000)
    base_url: str = Field("https://api.openai.com/v1", description="API地址")
    api_key: str = Field("", description="API密钥")
    model: str = Field("gpt-3.5-turbo", description="模型名称")


class LLMSettingsResponse(LLMSettingsRequest):
    """LLM配置响应"""
    pass


class SearchSettingsRequest(BaseModel):
    """搜索引擎配置请求"""
    provider: str = Field("searxng", description="搜索引擎提供商: searxng, tavily")
    enabled: bool = Field(True, description="是否启用网络搜索")
    max_results: int = Field(10, description="最大结果数", ge=1, le=50)
    language: str = Field("zh", description="搜索语言: zh, en")
    searxng_url: str = Field("http://localhost:8080", description="SearXNG地址")
    tavily_key: str = Field("", description="Tavily API密钥")
    tavily_depth: str = Field("basic", description="Tavily搜索深度: basic, advanced")


class SearchSettingsResponse(SearchSettingsRequest):
    """搜索引擎配置响应"""
    pass


class VectorSettingsRequest(BaseModel):
    """向量检索配置请求"""
    enabled: bool = Field(True, description="是否启用向量检索")
    provider: str = Field("xinference", description="向量服务提供商: xinference, siliconflow, openai")
    xinference_url: str = Field("http://localhost:9997", description="Xinference地址")
    embedding_model: str = Field("bge-large-zh-v1.5", description="Embedding模型")
    rerank_model: str = Field("bge-reranker-large", description="Rerank模型")
    vector_top_k: int = Field(20, description="向量检索Top K", ge=1, le=100)
    rerank_top_k: int = Field(5, description="Rerank Top K", ge=1, le=50)
    # 硅基流动/OpenAI兼容配置
    api_key: str = Field("", description="API密钥（硅基流动/OpenAI需要）")
    api_base_url: str = Field("https://api.siliconflow.cn/v1", description="API基础地址")


class VectorSettingsResponse(VectorSettingsRequest):
    """向量检索配置响应"""
    pass


class VisualSettingsRequest(BaseModel):
    """视觉模型配置请求"""
    enabled: bool = Field(True, description="是否启用视觉模型")
    provider: str = Field("paddleocr_vl", description="视觉模型提供商: paddleocr_vl, openai_vision")
    api_base_url: str = Field("http://localhost:8000/api/ocr", description="API基础地址")
    api_key: str = Field("", description="API密钥")
    model_name: str = Field("PaddleOCR-VL", description="模型名称")
    timeout: int = Field(30, description="超时时间(秒)", ge=5, le=300)


class VisualSettingsResponse(VisualSettingsRequest):
    """视觉模型配置响应"""
    pass


# ==================== 默认配置 ====================

DEFAULT_LLM_SETTINGS = {
    'provider': 'openai',
    'enabled': True,
    'temperature': 0.7,
    'max_tokens': 1000,
    'base_url': 'https://api.openai.com/v1',
    'api_key': '',
    'model': 'gpt-3.5-turbo'
}

DEFAULT_SEARCH_SETTINGS = {
    'provider': 'searxng',
    'enabled': True,
    'max_results': 10,
    'language': 'zh',
    'searxng_url': 'http://localhost:8080',
    'tavily_key': '',
    'tavily_depth': 'basic'
}

DEFAULT_VECTOR_SETTINGS = {
    'enabled': True,
    'provider': 'xinference',
    'xinference_url': 'http://localhost:9997',
    'embedding_model': 'bge-large-zh-v1.5',
    'rerank_model': 'bge-reranker-large',
    'vector_top_k': 20,
    'rerank_top_k': 5,
    'api_key': '',
    'api_base_url': 'https://api.siliconflow.cn/v1'
}

DEFAULT_VISUAL_SETTINGS = {
    'enabled': True,
    'provider': 'paddleocr_vl',
    'api_base_url': 'http://localhost:8000/api/ocr',
    'api_key': '',
    'model_name': 'PaddleOCR-VL',
    'timeout': 30
}


# ==================== 辅助函数 ====================

def _get_settings(db: Session, category: str, defaults: dict) -> dict:
    """获取指定类别的设置"""
    result = defaults.copy()
    
    items = db.query(SystemConfig).filter(SystemConfig.category == category).all()
    for item in items:
        if item.key in result:
            result[item.key] = item.value
    
    return result


def _save_settings(db: Session, category: str, settings: dict) -> None:
    """保存指定类别的设置"""
    for key, value in settings.items():
        config_item = db.query(SystemConfig).filter(
            SystemConfig.category == category,
            SystemConfig.key == key
        ).first()
        
        if config_item:
            config_item.value = value
            config_item.updated_at = get_china_now()
        else:
            config_item = SystemConfig(
                category=category,
                key=key,
                value=value
            )
            db.add(config_item)
    
    db.commit()


# ==================== LLM配置API ====================

@router.get("/llm", response_model=LLMSettingsResponse)
async def get_llm_settings(db: Session = Depends(get_db)) -> LLMSettingsResponse:
    """获取LLM配置"""
    settings = _get_settings(db, 'llm', DEFAULT_LLM_SETTINGS)
    return LLMSettingsResponse(**settings)


@router.put("/llm", response_model=LLMSettingsResponse)
async def update_llm_settings(
    request: LLMSettingsRequest,
    db: Session = Depends(get_db)
) -> LLMSettingsResponse:
    """更新LLM配置"""
    settings = request.model_dump()
    _save_settings(db, 'llm', settings)
    return LLMSettingsResponse(**settings)


# ==================== 搜索引擎配置API ====================

@router.get("/search", response_model=SearchSettingsResponse)
async def get_search_settings(db: Session = Depends(get_db)) -> SearchSettingsResponse:
    """获取搜索引擎配置"""
    settings = _get_settings(db, 'search', DEFAULT_SEARCH_SETTINGS)
    return SearchSettingsResponse(**settings)


@router.put("/search", response_model=SearchSettingsResponse)
async def update_search_settings(
    request: SearchSettingsRequest,
    db: Session = Depends(get_db)
) -> SearchSettingsResponse:
    """更新搜索引擎配置"""
    settings = request.model_dump()
    _save_settings(db, 'search', settings)
    return SearchSettingsResponse(**settings)


# ==================== 向量检索配置API ====================

@router.get("/vector", response_model=VectorSettingsResponse)
async def get_vector_settings(db: Session = Depends(get_db)) -> VectorSettingsResponse:
    """获取向量检索配置"""
    settings = _get_settings(db, 'vector', DEFAULT_VECTOR_SETTINGS)
    return VectorSettingsResponse(**settings)


@router.put("/vector", response_model=VectorSettingsResponse)
async def update_vector_settings(
    request: VectorSettingsRequest,
    db: Session = Depends(get_db)
) -> VectorSettingsResponse:
    """更新向量检索配置"""
    settings = request.model_dump()
    _save_settings(db, 'vector', settings)
    return VectorSettingsResponse(**settings)


# ==================== 测试连接API ====================

class TestSearchRequest(BaseModel):
    """测试搜索连接请求（可选参数，不传则使用数据库配置）"""
    provider: Optional[str] = None
    searxng_url: Optional[str] = None
    tavily_key: Optional[str] = None


class TestLLMRequest(BaseModel):
    """测试LLM连接请求（可选参数，不传则使用数据库配置）"""
    provider: Optional[str] = None
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    enabled: Optional[bool] = None  # Allow overriding enabled check checking form state


class TestVisualRequest(BaseModel):
    """测试视觉模型连接请求"""
    provider: Optional[str] = None
    api_base_url: Optional[str] = None
    api_key: Optional[str] = None
    model_name: Optional[str] = None
    timeout: Optional[int] = None
    enabled: Optional[bool] = None


@router.post("/llm/test")
async def test_llm_connection(
    request: Optional[TestLLMRequest] = None,
    db: Session = Depends(get_db)
):
    """测试LLM连接"""
    settings = _get_settings(db, 'llm', DEFAULT_LLM_SETTINGS)
    
    # 覆盖配置
    if request:
        if request.provider:
            settings['provider'] = request.provider
        if request.base_url:
            settings['base_url'] = request.base_url
        if request.api_key is not None: # Empty string is valid for some providers
            settings['api_key'] = request.api_key
        if request.model:
            settings['model'] = request.model
        if request.enabled is not None:
             settings['enabled'] = request.enabled
    
    if not settings.get('enabled'):
        return {"success": False, "message": "LLM未启用"}
    
    try:
        from app.services.llm_client import LLMClient, LLMProvider, Message
        
        provider_str = settings.get('provider', 'openai')
        try:
            provider = LLMProvider(provider_str)
        except ValueError:
            return {"success": False, "message": f"不支持的提供商: {provider_str}"}
            
        client = LLMClient(
            provider=provider,
            base_url=settings.get('base_url'),
            api_key=settings.get('api_key'),
            model=settings.get('model'),
            timeout=10.0 # Short timeout for test
        )
        
        # 尝试发送一个简单的请求
        try:
            response = await client.chat_completion(
                messages=[Message(role="user", content="Hello")],
                max_tokens=10
            )
            return {"success": True, "message": f"连接成功! 模型回复: {response[:20]}..."}
        finally:
            await client.close()
            
    except Exception as e:
        import traceback
        return {"success": False, "message": f"连接测试失败: {str(e)}"}


@router.post("/search/test")
async def test_search_connection(
    request: Optional[TestSearchRequest] = None,
    db: Session = Depends(get_db)
):
    """测试搜索引擎连接
    
    可以传入参数测试指定配置，不传则使用数据库中保存的配置
    """
    settings = _get_settings(db, 'search', DEFAULT_SEARCH_SETTINGS)
    
    # 如果传入了参数，使用传入的值覆盖
    if request:
        if request.provider:
            settings['provider'] = request.provider
        if request.searxng_url:
            settings['searxng_url'] = request.searxng_url
        if request.tavily_key:
            settings['tavily_key'] = request.tavily_key
    
    if not settings.get('enabled'):
        return {"success": False, "message": "网络搜索未启用"}
    
    provider = settings.get('provider', 'searxng')
    
    try:
        import httpx
        
        if provider == 'searxng':
            url = settings.get('searxng_url', 'http://localhost:8080')
            # 移除末尾的斜杠
            url = url.rstrip('/')
            
            async with httpx.AsyncClient(timeout=15.0) as client:
                # 首先尝试访问根路径检查服务是否可用
                try:
                    root_response = await client.get(url)
                    if root_response.status_code >= 500:
                        return {"success": False, "message": f"SearXNG服务错误: {root_response.status_code}"}
                except httpx.ConnectError as e:
                    return {"success": False, "message": f"无法连接到SearXNG服务器: {url}，请检查地址是否正确"}
                except httpx.TimeoutException:
                    return {"success": False, "message": f"连接SearXNG超时: {url}"}
                
                # 然后尝试搜索API
                try:
                    search_response = await client.get(
                        f"{url}/search", 
                        params={'q': 'test', 'format': 'json'},
                        timeout=15.0
                    )
                    if search_response.status_code == 200:
                        return {"success": True, "message": f"SearXNG连接测试成功 ({url})"}
                    else:
                        # 即使搜索API返回非200，只要服务可达就算成功
                        return {"success": True, "message": f"SearXNG服务可达，搜索API返回: {search_response.status_code}"}
                except Exception as search_error:
                    # 如果根路径可达但搜索API失败，仍然认为连接成功
                    return {"success": True, "message": f"SearXNG服务可达 ({url})，搜索API可能需要配置"}
        
        elif provider == 'tavily':
            api_key = settings.get('tavily_key', '')
            if not api_key:
                return {"success": False, "message": "Tavily API密钥未配置"}
            
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        'api_key': api_key,
                        'query': 'test',
                        'max_results': 1
                    }
                )
                if response.status_code == 200:
                    return {"success": True, "message": "Tavily连接测试成功"}
                elif response.status_code == 401:
                    return {"success": False, "message": "Tavily API密钥无效"}
                else:
                    return {"success": False, "message": f"Tavily返回错误: {response.status_code}"}
        
        return {"success": False, "message": f"不支持的搜索引擎: {provider}"}
        
    except httpx.ConnectError as e:
        return {"success": False, "message": f"无法连接到服务器，请检查网络和地址是否正确"}
    except httpx.TimeoutException:
        return {"success": False, "message": "连接超时，请检查服务器是否可达"}
    except Exception as e:
        return {"success": False, "message": f"连接测试失败: {str(e)}"}


@router.post("/vector/test")
async def test_vector_connection(
    request_data: dict = Body(default=None),
    db: Session = Depends(get_db)
):
    """测试向量检索连接"""
    # 如果请求体中有数据，使用请求体中的数据；否则使用数据库中保存的配置
    if request_data:
        settings = request_data
    else:
        settings = _get_settings(db, 'vector', DEFAULT_VECTOR_SETTINGS)
    
    if not settings.get('enabled'):
        return {"success": False, "message": "向量检索未启用"}
    
    provider = settings.get('provider', 'xinference')
    embedding_model = settings.get('embedding_model', '')
    rerank_model = settings.get('rerank_model', '')
    
    if not embedding_model:
        return {"success": False, "message": "Embedding模型未配置"}
    
    try:
        import httpx
        
        if provider == 'siliconflow' or provider == 'openai':
            # 硅基流动/OpenAI兼容API
            api_key = settings.get('api_key', '')
            api_base_url = settings.get('api_base_url', 'https://api.siliconflow.cn/v1')
            
            if not api_key:
                return {"success": False, "message": "API密钥未配置"}
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                # 测试embedding接口
                embedding_response = await client.post(
                    f"{api_base_url.rstrip('/')}/embeddings",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": embedding_model,
                        "input": "测试连接",
                        "encoding_format": "float"
                    }
                )
                
                if embedding_response.status_code != 200:
                    error_text = embedding_response.text[:300]
                    if embedding_response.status_code == 401:
                        return {"success": False, "message": "API密钥无效"}
                    elif embedding_response.status_code == 404:
                        return {"success": False, "message": f"Embedding模型 {embedding_model} 未找到"}
                    else:
                        return {"success": False, "message": f"Embedding测试失败: {embedding_response.status_code} - {error_text}"}
                
                embedding_data = embedding_response.json()
                if "data" not in embedding_data or len(embedding_data["data"]) == 0:
                    return {"success": False, "message": "Embedding返回数据格式异常"}
                
                # 获取向量维度
                vector_dim = len(embedding_data["data"][0]["embedding"])
                
                # 测试rerank接口（如果配置了rerank模型）
                if rerank_model:
                    rerank_response = await client.post(
                        f"{api_base_url.rstrip('/')}/rerank",
                        headers={
                            "Authorization": f"Bearer {api_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": rerank_model,
                            "query": "测试查询",
                            "documents": ["测试文档1", "测试文档2"],
                            "top_n": 2
                        }
                    )
                    
                    if rerank_response.status_code != 200:
                        if rerank_response.status_code == 404:
                            return {"success": True, "message": f"Embedding模型正常（维度:{vector_dim}），但Rerank模型 {rerank_model} 未找到"}
                        else:
                            return {"success": True, "message": f"Embedding模型正常（维度:{vector_dim}），但Rerank测试失败: {rerank_response.status_code}"}
                    
                    return {"success": True, "message": f"连接成功！Embedding模型 {embedding_model}（维度:{vector_dim}）和 Rerank模型 {rerank_model} 均正常"}
                else:
                    return {"success": True, "message": f"连接成功！Embedding模型 {embedding_model}（维度:{vector_dim}）正常工作"}
        
        else:
            # Xinference
            xinference_url = settings.get('xinference_url', '')
            
            if not xinference_url:
                return {"success": False, "message": "Xinference地址未配置"}
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                # 测试embedding接口
                embedding_response = await client.post(
                    f"{xinference_url.rstrip('/')}/v1/embeddings",
                    json={
                        "model": embedding_model,
                        "input": "测试连接"
                    }
                )
                
                if embedding_response.status_code != 200:
                    if embedding_response.status_code == 404:
                        return {"success": False, "message": f"Embedding模型 {embedding_model} 未找到，请检查模型名称是否正确"}
                    else:
                        return {"success": False, "message": f"Embedding测试失败: {embedding_response.status_code} - {embedding_response.text[:200]}"}
                
                embedding_data = embedding_response.json()
                if "data" not in embedding_data or len(embedding_data["data"]) == 0:
                    return {"success": False, "message": "Embedding返回数据格式异常"}
                
                # 测试rerank接口（如果配置了rerank模型）
                if rerank_model:
                    rerank_response = await client.post(
                        f"{xinference_url.rstrip('/')}/v1/rerank",
                        json={
                            "model": rerank_model,
                            "query": "测试查询",
                            "documents": ["测试文档1", "测试文档2"],
                            "top_n": 2
                        }
                    )
                    
                    if rerank_response.status_code != 200:
                        if rerank_response.status_code == 404:
                            return {"success": False, "message": f"Embedding模型正常，但Rerank模型 {rerank_model} 未找到，请检查模型名称是否正确"}
                        else:
                            return {"success": False, "message": f"Embedding模型正常，但Rerank测试失败: {rerank_response.status_code} - {rerank_response.text[:200]}"}
                    
                    rerank_data = rerank_response.json()
                    if "results" not in rerank_data:
                        return {"success": False, "message": "Embedding模型正常，但Rerank返回数据格式异常"}
                    
                    return {"success": True, "message": f"连接成功！Embedding模型 {embedding_model} 和 Rerank模型 {rerank_model} 均正常工作"}
                else:
                    return {"success": True, "message": f"连接成功！Embedding模型 {embedding_model} 正常工作（未配置Rerank模型）"}
                
    except httpx.ConnectError:
        return {"success": False, "message": f"无法连接到服务，请检查地址是否正确"}
    except httpx.TimeoutException:
        return {"success": False, "message": f"连接服务超时"}
    except Exception as e:
        return {"success": False, "message": f"测试连接失败: {str(e)}"}


@router.post("/visual/test")
async def test_visual_connection(
    request: Optional[TestVisualRequest] = None,
    db: Session = Depends(get_db)
):
    """测试视觉模型连接"""
    settings = _get_settings(db, 'visual', DEFAULT_VISUAL_SETTINGS)
    
    if request:
        if request.provider: settings['provider'] = request.provider
        if request.api_base_url: settings['api_base_url'] = request.api_base_url
        if request.api_key is not None: settings['api_key'] = request.api_key
        if request.model_name: settings['model_name'] = request.model_name
        if request.timeout: settings['timeout'] = request.timeout
        if request.enabled is not None: settings['enabled'] = request.enabled
            
    if not settings.get('enabled'):
        return {"success": False, "message": "视觉模型未启用"}
    
    provider = settings.get('provider', 'paddleocr_vl')
    base_url = settings.get('api_base_url', '').rstrip('/')
    api_key = settings.get('api_key', '')
    
    import httpx
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            if provider == 'openai_vision':
                # Test OpenAI compatible vision endpoint
                if not api_key:
                    return {"success": False, "message": "API密钥未配置"}
                    
                # Just check models endpoint to verify connectivity/auth
                response = await client.get(
                    f"{base_url}/models",
                    headers={"Authorization": f"Bearer {api_key}"}
                )
                
                if response.status_code == 200:
                    return {"success": True, "message": "连接成功 (OpenAI Vision)"}
                elif response.status_code == 401:
                    return {"success": False, "message": "API密钥无效"}
                else:
                    return {"success": False, "message": f"连接失败: {response.status_code}"}
            
            elif provider == 'paddleocr_vl':
                # Test PaddleOCR-VL endpoint
                # Assuming simple health check or root access
                try:
                    response = await client.get(base_url)
                    if response.status_code < 500:
                         return {"success": True, "message": f"连接成功 (PaddleOCR-VL)，状态码: {response.status_code}"}
                    else:
                         return {"success": False, "message": f"服务返回错误: {response.status_code}"}
                except httpx.ConnectError:
                     return {"success": False, "message": "无法连接到PaddleOCR-VL服务"}
            
            else:
                 return {"success": False, "message": f"未知的提供商: {provider}"}
                 
    except Exception as e:
        return {"success": False, "message": f"连接测试异常: {str(e)}"}
