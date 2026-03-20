"""
LLM客户端单元测试
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.llm_client import LLMClient, LLMProvider, Message


@pytest.mark.asyncio
async def test_llm_client_initialization():
    """测试LLM客户端初始化"""
    # OpenAI provider
    client = LLMClient(provider=LLMProvider.OPENAI)
    assert client.provider == LLMProvider.OPENAI
    assert client.model is not None
    await client.close()
    
    # Ollama provider
    client = LLMClient(provider=LLMProvider.OLLAMA)
    assert client.provider == LLMProvider.OLLAMA
    await client.close()
    
    # Xinference provider
    client = LLMClient(provider=LLMProvider.XINFERENCE)
    assert client.provider == LLMProvider.XINFERENCE
    await client.close()


@pytest.mark.asyncio
async def test_message_creation():
    """测试消息创建"""
    msg = Message(role="user", content="Hello")
    assert msg.role == "user"
    assert msg.content == "Hello"
    assert msg.to_dict() == {"role": "user", "content": "Hello"}


@pytest.mark.asyncio
async def test_chat_completion_openai_format():
    """测试OpenAI格式的聊天补全"""
    client = LLMClient(provider=LLMProvider.OPENAI)
    
    # Mock HTTP响应
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "这是一个测试回复"
                }
            }
        ]
    }
    mock_response.raise_for_status = MagicMock()
    
    with patch.object(client.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        messages = [Message(role="user", content="你好")]
        result = await client.chat_completion(messages)
        
        assert result == "这是一个测试回复"
        mock_post.assert_called_once()
    
    await client.close()


@pytest.mark.asyncio
async def test_chat_completion_ollama_format():
    """测试Ollama格式的聊天补全"""
    client = LLMClient(provider=LLMProvider.OLLAMA)
    
    # Mock HTTP响应
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "message": {
            "content": "这是Ollama的回复"
        }
    }
    mock_response.raise_for_status = MagicMock()
    
    with patch.object(client.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        messages = [Message(role="user", content="你好")]
        result = await client.chat_completion(messages)
        
        assert result == "这是Ollama的回复"
        mock_post.assert_called_once()
    
    await client.close()


@pytest.mark.asyncio
async def test_generate_answer():
    """测试生成答案"""
    client = LLMClient(provider=LLMProvider.OPENAI)
    
    # Mock HTTP响应
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "根据提供的信息，答案是..."
                }
            }
        ]
    }
    mock_response.raise_for_status = MagicMock()
    
    with patch.object(client.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        result = await client.generate_answer(
            query="如何申请奖学金",
            context="奖学金申请流程：1. 登录系统..."
        )
        
        assert "答案" in result
        mock_post.assert_called_once()
    
    await client.close()


@pytest.mark.asyncio
async def test_summarize_documents():
    """测试文档总结"""
    client = LLMClient(provider=LLMProvider.OPENAI)
    
    # Mock HTTP响应
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": "总结：文档1和文档2都提到了..."
                }
            }
        ]
    }
    mock_response.raise_for_status = MagicMock()
    
    with patch.object(client.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.return_value = mock_response
        
        documents = [
            {
                "title": "文档1",
                "content": "内容1",
                "url": "http://example.com/1"
            },
            {
                "title": "文档2",
                "content": "内容2",
                "url": "http://example.com/2"
            }
        ]
        
        result = await client.summarize_documents(
            documents=documents,
            query="测试查询"
        )
        
        assert "总结" in result
        mock_post.assert_called_once()
    
    await client.close()


@pytest.mark.asyncio
async def test_context_manager():
    """测试异步上下文管理器"""
    async with LLMClient(provider=LLMProvider.OPENAI) as client:
        assert client is not None
        assert client.client is not None
    
    # 客户端应该已经关闭
    # 注意：httpx.AsyncClient关闭后仍然可以访问，但不能发送请求


@pytest.mark.asyncio
async def test_error_handling():
    """测试错误处理"""
    client = LLMClient(provider=LLMProvider.OPENAI)
    
    # Mock HTTP错误
    with patch.object(client.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.side_effect = Exception("网络错误")
        
        messages = [Message(role="user", content="你好")]
        
        with pytest.raises(Exception):
            await client.chat_completion(messages)
    
    await client.close()
