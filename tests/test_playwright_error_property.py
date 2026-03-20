"""
Playwright错误处理属性测试
需求: 4.6

属性14: Playwright超时错误处理
对于任何Playwright操作超时或失败的情况，系统应该返回包含错误信息的结果对象
并终止操作，不应该无限等待。

Feature: campus-knowledge-agent, Property 14: Playwright超时错误处理
"""

import pytest
from hypothesis import given, strategies as st, settings as hypothesis_settings
from unittest.mock import AsyncMock, patch
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

from app.services.playwright_mcp import (
    PlaywrightMCP,
    OperationInstruction,
    OperationStatus
)


@pytest.mark.asyncio
@given(
    timeout=st.integers(min_value=1000, max_value=10000)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_14_timeout_returns_error_result(timeout):
    """
    属性14: 超时返回错误结果
    
    当操作超时时，应该返回包含错误信息的结果对象
    """
    playwright_mcp = PlaywrightMCP(timeout=timeout)
    
    # Mock浏览器和页面，模拟超时
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock(side_effect=PlaywrightTimeoutError("Navigation timeout"))
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试超时",
        steps=[],
        max_duration=1
    )
    
    # 执行操作
    result = await playwright_mcp.execute_operation(instruction)
    
    # 验证返回错误结果
    assert result.success is False
    assert result.error is not None
    assert len(result.error) > 0
    assert "超时" in result.error or "timeout" in result.error.lower()
    
    # 验证操作步骤中记录了超时
    timeout_steps = [step for step in result.operation_steps if step.action == "timeout"]
    assert len(timeout_steps) > 0


@pytest.mark.asyncio
@given(
    error_message=st.text(min_size=1, max_size=100)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_14_error_returns_error_result(error_message):
    """
    属性14: 错误返回错误结果
    
    当操作失败时，应该返回包含错误信息的结果对象
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # Mock浏览器和页面，模拟错误
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock(side_effect=Exception(error_message))
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试错误",
        steps=[],
        max_duration=10
    )
    
    # 执行操作
    result = await playwright_mcp.execute_operation(instruction)
    
    # 验证返回错误结果
    assert result.success is False
    assert result.error is not None
    assert len(result.error) > 0
    
    # 验证操作步骤中记录了错误
    error_steps = [step for step in result.operation_steps if step.action == "error"]
    assert len(error_steps) > 0


@pytest.mark.asyncio
@given(
    num_retries=st.integers(min_value=0, max_value=3)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_14_operation_terminates(num_retries):
    """
    属性14: 操作终止
    
    当操作失败时，应该终止操作而不是无限重试
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # Mock浏览器和页面
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    call_count = 0
    
    async def mock_goto(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        raise Exception("测试错误")
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = mock_goto
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试终止",
        steps=[],
        max_duration=10
    )
    
    # 执行操作
    result = await playwright_mcp.execute_operation(instruction)
    
    # 验证操作失败
    assert result.success is False
    
    # 验证没有无限重试（调用次数应该有限）
    assert call_count <= 5, "操作应该在有限次数内终止"


@pytest.mark.asyncio
@given(
    timeout=st.integers(min_value=1000, max_value=5000)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_14_timeout_configuration(timeout):
    """
    属性14: 超时配置
    
    系统应该遵守配置的超时时间
    """
    playwright_mcp = PlaywrightMCP(timeout=timeout)
    
    # 验证超时配置
    assert playwright_mcp.timeout == timeout
    
    # Mock浏览器和页面
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.set_default_timeout = AsyncMock()
    mock_page.goto = AsyncMock()
    mock_page.wait_for_load_state = AsyncMock()
    mock_page.query_selector = AsyncMock(return_value=AsyncMock(
        inner_text=AsyncMock(return_value="测试")
    ))
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试",
        steps=[],
        max_duration=10
    )
    
    await playwright_mcp.execute_operation(instruction)
    
    # 验证设置了超时
    mock_page.set_default_timeout.assert_called_once_with(timeout)


@pytest.mark.asyncio
async def test_property_14_cancel_operation_terminates():
    """
    属性14: 取消操作终止
    
    当取消操作时，应该立即终止
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # 添加一些步骤
    playwright_mcp._add_step("start", "开始")
    playwright_mcp._add_step("process", "处理中")
    
    # 取消操作
    await playwright_mcp.cancel_operation()
    
    # 验证操作被取消
    assert playwright_mcp._is_cancelled is True
    
    # 验证进度状态
    progress = playwright_mcp.get_operation_progress()
    assert progress.status == OperationStatus.CANCELLED


@pytest.mark.asyncio
@given(
    error_type=st.sampled_from([
        "timeout",
        "network_error",
        "element_not_found",
        "javascript_error"
    ])
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_14_different_error_types(error_type):
    """
    属性14: 不同错误类型处理
    
    系统应该能够处理不同类型的错误
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # Mock不同类型的错误
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    error_messages = {
        "timeout": PlaywrightTimeoutError("Timeout"),
        "network_error": Exception("Network error"),
        "element_not_found": Exception("Element not found"),
        "javascript_error": Exception("JavaScript error")
    }
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock(side_effect=error_messages[error_type])
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试错误类型",
        steps=[],
        max_duration=10
    )
    
    # 执行操作
    result = await playwright_mcp.execute_operation(instruction)
    
    # 验证返回错误结果
    assert result.success is False
    assert result.error is not None
    
    # 验证错误信息不为空
    assert len(result.error) > 0


@pytest.mark.asyncio
async def test_property_14_cleanup_after_error():
    """
    属性14: 错误后清理
    
    当操作失败时，应该清理资源（关闭页面）
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # Mock浏览器和页面
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock(side_effect=Exception("测试错误"))
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试清理",
        steps=[],
        max_duration=10
    )
    
    # 执行操作
    await playwright_mcp.execute_operation(instruction)
    
    # 验证页面被关闭
    mock_page.close.assert_called()
    
    # 验证当前页面被清空
    assert playwright_mcp._current_page is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
