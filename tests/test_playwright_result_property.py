"""
Playwright结果格式属性测试
需求: 4.4

属性12: Playwright返回结构化数据
对于任何Playwright成功执行的操作，返回结果必须是结构化的数据对象，
包含提取的内容和操作步骤列表。

Feature: campus-knowledge-agent, Property 12: Playwright返回结构化数据
"""

import pytest
from hypothesis import given, strategies as st, settings as hypothesis_settings
from unittest.mock import AsyncMock

from app.services.playwright_mcp import (
    PlaywrightMCP,
    OperationInstruction,
    WebOperationResult
)


# 生成操作指令的策略
@st.composite
def operation_instruction_strategy(draw):
    """生成操作指令"""
    url = draw(st.sampled_from([
        "https://example.com",
        "https://test.edu.cn",
        "https://university.edu.cn/news"
    ]))
    
    goal = draw(st.text(min_size=1, max_size=50, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd'),
        whitelist_characters=' '
    )))
    
    max_duration = draw(st.integers(min_value=5, max_value=60))
    
    return OperationInstruction(
        target_url=url,
        goal=goal,
        steps=[],
        max_duration=max_duration
    )


@pytest.mark.asyncio
@given(instruction=operation_instruction_strategy())
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_12_playwright_returns_structured_data(instruction):
    """
    属性12: Playwright返回结构化数据
    
    对于任何Playwright成功执行的操作，返回结果必须是结构化的数据对象，
    包含提取的内容和操作步骤列表。
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # Mock浏览器和页面
    mock_browser = AsyncMock()
    mock_page = AsyncMock()
    mock_element = AsyncMock()
    
    mock_browser.new_page = AsyncMock(return_value=mock_page)
    mock_page.goto = AsyncMock()
    mock_page.wait_for_load_state = AsyncMock()
    mock_page.query_selector = AsyncMock(return_value=mock_element)
    mock_element.inner_text = AsyncMock(return_value="测试内容")
    mock_page.close = AsyncMock()
    
    playwright_mcp._browser = mock_browser
    
    # 执行操作
    result = await playwright_mcp.execute_operation(instruction)
    
    # 验证返回结果是WebOperationResult对象
    assert isinstance(result, WebOperationResult)
    
    # 验证必需字段存在
    assert hasattr(result, 'success')
    assert hasattr(result, 'extracted_content')
    assert hasattr(result, 'operation_steps')
    assert hasattr(result, 'url')
    
    # 验证字段类型
    assert isinstance(result.success, bool)
    assert isinstance(result.extracted_content, str)
    assert isinstance(result.operation_steps, list)
    assert isinstance(result.url, str)
    
    # 如果操作成功，必须有提取的内容和操作步骤
    if result.success:
        assert len(result.operation_steps) > 0, "成功的操作必须有操作步骤记录"
        
        # 验证操作步骤的结构
        for step in result.operation_steps:
            assert hasattr(step, 'action')
            assert hasattr(step, 'description')
            assert hasattr(step, 'timestamp')
    
    # 验证可以转换为字典
    result_dict = result.to_dict()
    assert isinstance(result_dict, dict)
    assert 'success' in result_dict
    assert 'extracted_content' in result_dict
    assert 'operation_steps' in result_dict
    assert 'url' in result_dict


@pytest.mark.asyncio
@given(
    url=st.sampled_from([
        "https://example.com",
        "https://test.edu.cn"
    ]),
    content=st.text(min_size=0, max_size=1000)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_12_result_structure_consistency(url, content):
    """
    属性12: 结果结构一致性
    
    无论操作成功或失败，返回结果的结构应该保持一致
    """
    # 创建成功的结果
    success_result = WebOperationResult(
        success=True,
        extracted_content=content,
        operation_steps=[],
        url=url,
        screenshots=[],
        error=None
    )
    
    # 创建失败的结果
    failure_result = WebOperationResult(
        success=False,
        extracted_content="",
        operation_steps=[],
        url=url,
        screenshots=[],
        error="测试错误"
    )
    
    # 验证两者都有相同的字段
    success_dict = success_result.to_dict()
    failure_dict = failure_result.to_dict()
    
    assert set(success_dict.keys()) == set(failure_dict.keys()), \
        "成功和失败的结果应该有相同的字段结构"
    
    # 验证必需字段
    required_fields = {'success', 'extracted_content', 'operation_steps', 'url'}
    assert required_fields.issubset(success_dict.keys())
    assert required_fields.issubset(failure_dict.keys())


@pytest.mark.asyncio
@given(
    num_steps=st.integers(min_value=1, max_value=10)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_12_operation_steps_structure(num_steps):
    """
    属性12: 操作步骤结构
    
    操作步骤列表中的每个步骤都应该有完整的结构
    """
    from app.services.playwright_mcp import OperationStep
    
    steps = []
    for i in range(num_steps):
        step = OperationStep(
            action=f"action_{i}",
            description=f"描述_{i}"
        )
        steps.append(step)
    
    result = WebOperationResult(
        success=True,
        extracted_content="测试",
        operation_steps=steps,
        url="https://example.com",
        screenshots=[],
        error=None
    )
    
    # 验证操作步骤数量
    assert len(result.operation_steps) == num_steps
    
    # 验证每个步骤的结构
    result_dict = result.to_dict()
    for step_dict in result_dict['operation_steps']:
        assert 'action' in step_dict
        assert 'description' in step_dict
        assert 'timestamp' in step_dict
        assert isinstance(step_dict['action'], str)
        assert isinstance(step_dict['description'], str)
        assert isinstance(step_dict['timestamp'], str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
