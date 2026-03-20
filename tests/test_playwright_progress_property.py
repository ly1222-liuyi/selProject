"""
Playwright操作进度可见性属性测试
需求: 4.5, 6.5

属性13: Playwright操作进度可见性
对于任何使用Playwright的查询，生成的答案必须包含操作过程的关键步骤信息，
使操作过程对用户可见。

Feature: campus-knowledge-agent, Property 13: Playwright操作进度可见性
"""

import pytest
from hypothesis import given, strategies as st, settings as hypothesis_settings
from unittest.mock import AsyncMock

from app.services.playwright_mcp import (
    PlaywrightMCP,
    OperationInstruction,
    OperationStatus
)
from app.services.query_agent import QueryAgent, RetrievalMethod
from app.services.retrieval import RetrievalService


@pytest.mark.asyncio
@given(
    num_steps=st.integers(min_value=1, max_value=10)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_13_operation_steps_visible(num_steps):
    """
    属性13: 操作步骤可见性
    
    对于任何Playwright操作，操作步骤必须被记录并可以查询
    """
    playwright_mcp = PlaywrightMCP(timeout=5000)
    
    # 添加多个操作步骤
    for i in range(num_steps):
        playwright_mcp._add_step(f"action_{i}", f"执行操作 {i}")
    
    # 获取操作进度
    progress = playwright_mcp.get_operation_progress()
    
    # 验证进度信息可见
    assert progress.completed_steps == num_steps
    assert progress.current_step is not None
    assert len(progress.current_step) > 0
    
    # 验证操作步骤列表
    assert len(playwright_mcp._operation_steps) == num_steps
    
    # 验证每个步骤都有描述
    for step in playwright_mcp._operation_steps:
        assert step.description is not None
        assert len(step.description) > 0


@pytest.mark.asyncio
@given(
    query=st.text(min_size=1, max_size=50, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd'),
        whitelist_characters=' '
    ))
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_13_answer_contains_operation_steps(query):
    """
    属性13: 答案包含操作步骤
    
    对于使用Playwright的查询，生成的答案必须包含操作步骤信息
    """
    # Mock检索服务
    mock_retrieval = AsyncMock(spec=RetrievalService)
    
    # Mock Playwright MCP
    mock_playwright = AsyncMock()
    mock_playwright.execute_operation = AsyncMock(return_value=AsyncMock(
        success=True,
        extracted_content="测试内容",
        operation_steps=[
            AsyncMock(action="navigate", description="导航到页面", to_dict=lambda: {
                'action': 'navigate',
                'description': '导航到页面',
                'timestamp': '2024-01-01T00:00:00'
            }),
            AsyncMock(action="extract", description="提取内容", to_dict=lambda: {
                'action': 'extract',
                'description': '提取内容',
                'timestamp': '2024-01-01T00:00:01'
            })
        ],
        url="https://example.com",
        screenshots=[],
        error=None,
        to_dict=lambda: {
            'success': True,
            'extracted_content': '测试内容',
            'operation_steps': [
                {'action': 'navigate', 'description': '导航到页面', 'timestamp': '2024-01-01T00:00:00'},
                {'action': 'extract', 'description': '提取内容', 'timestamp': '2024-01-01T00:00:01'}
            ],
            'url': 'https://example.com',
            'screenshots': [],
            'error': None
        }
    ))
    
    # 创建Query Agent
    agent = QueryAgent(
        retrieval_service=mock_retrieval,
        playwright_mcp=mock_playwright
    )
    
    # Mock知识库和网络搜索返回空结果
    agent._search_knowledge_base = AsyncMock(return_value=[])
    agent._search_web = AsyncMock(return_value=[])
    agent._infer_target_url = lambda q: "https://example.com"
    
    # 执行查询
    answer = await agent.answer_query(query)
    
    # 验证答案使用了Playwright
    assert answer.retrieval_method == RetrievalMethod.PLAYWRIGHT
    
    # 验证答案内容包含操作步骤信息
    assert "操作步骤" in answer.content or "operation" in answer.content.lower()
    
    # 验证来源信息
    assert len(answer.sources) > 0
    assert answer.sources[0].type == 'live_operation'


@pytest.mark.asyncio
@given(
    action=st.text(min_size=1, max_size=20),
    description=st.text(min_size=1, max_size=100)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_13_step_description_not_empty(action, description):
    """
    属性13: 步骤描述非空
    
    每个操作步骤的描述都不应该为空
    """
    from app.services.playwright_mcp import OperationStep
    
    step = OperationStep(action=action, description=description)
    
    # 验证描述非空
    assert step.description is not None
    assert len(step.description) > 0
    
    # 验证可以转换为字典
    step_dict = step.to_dict()
    assert 'description' in step_dict
    assert step_dict['description'] == description


@pytest.mark.asyncio
@given(
    status=st.sampled_from([
        OperationStatus.RUNNING,
        OperationStatus.COMPLETED,
        OperationStatus.FAILED,
        OperationStatus.TIMEOUT
    ])
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_13_progress_status_visible(status):
    """
    属性13: 进度状态可见
    
    操作进度的状态应该清晰可见
    """
    from app.services.playwright_mcp import OperationProgress
    
    progress = OperationProgress(
        current_step="测试步骤",
        completed_steps=5,
        total_steps=10,
        status=status
    )
    
    # 验证状态可见
    assert progress.status == status
    
    # 验证可以转换为字典
    progress_dict = progress.to_dict()
    assert 'status' in progress_dict
    assert progress_dict['status'] == status.value


@pytest.mark.asyncio
@given(
    num_operations=st.integers(min_value=1, max_value=5)
)
@hypothesis_settings(max_examples=5, deadline=None)
async def test_property_13_multiple_operations_tracking(num_operations):
    """
    属性13: 多个操作的跟踪
    
    系统应该能够跟踪多个操作的进度
    """
    operations = []
    
    for i in range(num_operations):
        playwright_mcp = PlaywrightMCP(timeout=5000)
        
        # 添加一些步骤
        playwright_mcp._add_step("start", f"开始操作 {i}")
        playwright_mcp._add_step("process", f"处理操作 {i}")
        
        progress = playwright_mcp.get_operation_progress()
        operations.append(progress)
    
    # 验证每个操作都有独立的进度
    assert len(operations) == num_operations
    
    for i, progress in enumerate(operations):
        assert progress.completed_steps >= 2
        assert f"操作 {i}" in progress.current_step


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
