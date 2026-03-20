"""
Playwright MCP服务测试
需求: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6

测试Playwright自动化网页操作功能
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from app.services.playwright_mcp import (
    PlaywrightMCP,
    OperationInstruction,
    OperationStep,
    OperationProgress,
    OperationStatus,
    WebOperationResult
)


@pytest.fixture
def playwright_mcp():
    """创建Playwright MCP实例"""
    return PlaywrightMCP(timeout=5000, max_instances=1)


@pytest.fixture
def operation_instruction():
    """创建操作指令"""
    return OperationInstruction(
        target_url="https://example.com",
        goal="获取页面标题",
        steps=["导航到页面", "提取标题"],
        max_duration=10
    )


class TestOperationStep:
    """测试操作步骤类"""
    
    def test_operation_step_creation(self):
        """测试创建操作步骤"""
        step = OperationStep(
            action="navigate",
            description="导航到页面"
        )
        
        assert step.action == "navigate"
        assert step.description == "导航到页面"
        assert isinstance(step.timestamp, datetime)
    
    def test_operation_step_to_dict(self):
        """测试操作步骤转换为字典"""
        step = OperationStep(
            action="click",
            description="点击按钮"
        )
        
        result = step.to_dict()
        
        assert result['action'] == "click"
        assert result['description'] == "点击按钮"
        assert 'timestamp' in result


class TestOperationProgress:
    """测试操作进度类"""
    
    def test_operation_progress_creation(self):
        """测试创建操作进度"""
        progress = OperationProgress(
            current_step="提取内容",
            completed_steps=2,
            total_steps=5,
            status=OperationStatus.RUNNING
        )
        
        assert progress.current_step == "提取内容"
        assert progress.completed_steps == 2
        assert progress.total_steps == 5
        assert progress.status == OperationStatus.RUNNING
    
    def test_operation_progress_to_dict(self):
        """测试操作进度转换为字典"""
        progress = OperationProgress(
            current_step="完成",
            completed_steps=5,
            total_steps=5,
            status=OperationStatus.COMPLETED
        )
        
        result = progress.to_dict()
        
        assert result['current_step'] == "完成"
        assert result['completed_steps'] == 5
        assert result['total_steps'] == 5
        assert result['status'] == "completed"


class TestWebOperationResult:
    """测试网页操作结果类"""
    
    def test_web_operation_result_success(self):
        """测试成功的操作结果"""
        steps = [
            OperationStep("navigate", "导航到页面"),
            OperationStep("extract", "提取内容")
        ]
        
        result = WebOperationResult(
            success=True,
            extracted_content="测试内容",
            operation_steps=steps,
            url="https://example.com",
            screenshots=[],
            error=None
        )
        
        assert result.success is True
        assert result.extracted_content == "测试内容"
        assert len(result.operation_steps) == 2
        assert result.url == "https://example.com"
        assert result.error is None
    
    def test_web_operation_result_failure(self):
        """测试失败的操作结果"""
        result = WebOperationResult(
            success=False,
            extracted_content="",
            operation_steps=[],
            url="https://example.com",
            screenshots=[],
            error="超时错误"
        )
        
        assert result.success is False
        assert result.extracted_content == ""
        assert result.error == "超时错误"
    
    def test_web_operation_result_to_dict(self):
        """测试操作结果转换为字典"""
        steps = [OperationStep("navigate", "导航")]
        
        result = WebOperationResult(
            success=True,
            extracted_content="内容",
            operation_steps=steps,
            url="https://example.com",
            screenshots=["screenshot1.png"],
            error=None
        )
        
        result_dict = result.to_dict()
        
        assert result_dict['success'] is True
        assert result_dict['extracted_content'] == "内容"
        assert len(result_dict['operation_steps']) == 1
        assert result_dict['url'] == "https://example.com"
        assert result_dict['screenshots'] == ["screenshot1.png"]


class TestPlaywrightMCP:
    """测试Playwright MCP服务"""
    
    def test_playwright_mcp_initialization(self, playwright_mcp):
        """测试Playwright MCP初始化"""
        assert playwright_mcp.timeout == 5000
        assert playwright_mcp.max_instances == 1
        assert playwright_mcp._browser is None
        assert playwright_mcp._current_page is None
    
    def test_get_operation_progress_no_steps(self, playwright_mcp):
        """测试获取操作进度（无步骤）"""
        progress = playwright_mcp.get_operation_progress()
        
        assert progress.current_step == "未开始"
        assert progress.completed_steps == 0
        assert progress.total_steps == 0
        assert progress.status == OperationStatus.RUNNING
    
    def test_add_step(self, playwright_mcp):
        """测试添加操作步骤"""
        playwright_mcp._add_step("navigate", "导航到页面")
        
        assert len(playwright_mcp._operation_steps) == 1
        assert playwright_mcp._operation_steps[0].action == "navigate"
        assert playwright_mcp._operation_steps[0].description == "导航到页面"
    
    def test_get_operation_progress_with_steps(self, playwright_mcp):
        """测试获取操作进度（有步骤）"""
        playwright_mcp._add_step("start", "开始")
        playwright_mcp._add_step("navigate", "导航")
        playwright_mcp._add_step("extract", "提取")
        
        progress = playwright_mcp.get_operation_progress()
        
        assert progress.completed_steps == 3
        assert progress.current_step == "提取"
        assert progress.status == OperationStatus.RUNNING
    
    def test_get_operation_progress_completed(self, playwright_mcp):
        """测试获取操作进度（已完成）"""
        playwright_mcp._add_step("start", "开始")
        playwright_mcp._add_step("complete", "完成")
        
        progress = playwright_mcp.get_operation_progress()
        
        assert progress.status == OperationStatus.COMPLETED
    
    def test_get_operation_progress_timeout(self, playwright_mcp):
        """测试获取操作进度（超时）"""
        playwright_mcp._add_step("start", "开始")
        playwright_mcp._add_step("timeout", "超时")
        
        progress = playwright_mcp.get_operation_progress()
        
        assert progress.status == OperationStatus.TIMEOUT
    
    def test_get_operation_progress_failed(self, playwright_mcp):
        """测试获取操作进度（失败）"""
        playwright_mcp._add_step("start", "开始")
        playwright_mcp._add_step("error", "错误")
        
        progress = playwright_mcp.get_operation_progress()
        
        assert progress.status == OperationStatus.FAILED
    
    @pytest.mark.asyncio
    async def test_cancel_operation(self, playwright_mcp):
        """测试取消操作"""
        await playwright_mcp.cancel_operation()
        
        assert playwright_mcp._is_cancelled is True
        assert len(playwright_mcp._operation_steps) == 1
        assert playwright_mcp._operation_steps[0].action == "cancel"


# 注意：以下测试需要实际的浏览器环境，在CI/CD中可能需要特殊配置
# 这里提供mock测试示例

@pytest.mark.asyncio
async def test_execute_operation_mock():
    """测试执行操作（mock）"""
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
    
    instruction = OperationInstruction(
        target_url="https://example.com",
        goal="测试",
        steps=[],
        max_duration=10
    )
    
    result = await playwright_mcp.execute_operation(instruction)
    
    assert result.success is True
    assert result.extracted_content == "测试内容"
    assert len(result.operation_steps) > 0
    assert result.url == "https://example.com"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
