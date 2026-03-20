"""
Playwright MCP服务
需求: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6

实现AI驱动的自动化网页操作
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum

from playwright.async_api import async_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
from app.config import settings


logger = logging.getLogger(__name__)


class OperationStatus(str, Enum):
    """操作状态枚举"""
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class OperationStep:
    """操作步骤"""
    
    def __init__(
        self,
        action: str,
        description: str,
        timestamp: Optional[datetime] = None
    ):
        self.action = action
        self.description = description
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'action': self.action,
            'description': self.description,
            'timestamp': self.timestamp.isoformat()
        }


class OperationProgress:
    """操作进度"""
    
    def __init__(
        self,
        current_step: str,
        completed_steps: int,
        total_steps: int,
        status: OperationStatus
    ):
        self.current_step = current_step
        self.completed_steps = completed_steps
        self.total_steps = total_steps
        self.status = status
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'current_step': self.current_step,
            'completed_steps': self.completed_steps,
            'total_steps': self.total_steps,
            'status': self.status.value
        }


class OperationInstruction:
    """操作指令"""
    
    def __init__(
        self,
        target_url: str,
        goal: str,
        steps: Optional[List[str]] = None,
        max_duration: int = 30
    ):
        self.target_url = target_url
        self.goal = goal
        self.steps = steps or []
        self.max_duration = max_duration


class WebOperationResult:
    """网页操作结果"""
    
    def __init__(
        self,
        success: bool,
        extracted_content: str,
        operation_steps: List[OperationStep],
        url: str,
        screenshots: Optional[List[str]] = None,
        error: Optional[str] = None
    ):
        self.success = success
        self.extracted_content = extracted_content
        self.operation_steps = operation_steps
        self.url = url
        self.screenshots = screenshots or []
        self.error = error
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'success': self.success,
            'extracted_content': self.extracted_content,
            'operation_steps': [step.to_dict() for step in self.operation_steps],
            'url': self.url,
            'screenshots': self.screenshots,
            'error': self.error
        }


class PlaywrightMCP:
    """
    Playwright MCP服务
    执行AI驱动的自动化网页操作
    """
    
    def __init__(
        self,
        timeout: int = 30000,
        max_instances: int = 3
    ):
        """
        初始化Playwright MCP
        
        Args:
            timeout: 操作超时时间（毫秒）
            max_instances: 最大浏览器实例数
        """
        self.timeout = timeout
        self.max_instances = max_instances
        self._browser: Optional[Browser] = None
        self._playwright = None
        self._current_page: Optional[Page] = None
        self._operation_steps: List[OperationStep] = []
        self._operation_progress: Optional[OperationProgress] = None
        self._is_cancelled = False
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self._start_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self._stop_browser()
    
    async def _start_browser(self):
        """启动浏览器"""
        try:
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=True
            )
            logger.info("浏览器启动成功")
        except Exception as e:
            logger.error(f"浏览器启动失败: {e}")
            raise
    
    async def _stop_browser(self):
        """停止浏览器"""
        try:
            if self._current_page:
                await self._current_page.close()
                self._current_page = None
            
            if self._browser:
                await self._browser.close()
                self._browser = None
            
            if self._playwright:
                await self._playwright.stop()
                self._playwright = None
            
            logger.info("浏览器已关闭")
        except Exception as e:
            logger.error(f"关闭浏览器失败: {e}")

    
    async def execute_operation(
        self,
        instruction: OperationInstruction
    ) -> WebOperationResult:
        """
        执行网页操作
        
        Args:
            instruction: 操作指令
            
        Returns:
            WebOperationResult: 操作结果
            
        需求: 4.2, 4.3, 4.4, 4.5, 4.6
        """
        self._operation_steps = []
        self._is_cancelled = False
        
        try:
            # 创建新页面
            if not self._browser:
                await self._start_browser()
            
            self._current_page = await self._browser.new_page()
            self._current_page.set_default_timeout(self.timeout)
            
            # 记录开始步骤
            self._add_step("start", f"开始执行操作: {instruction.goal}")
            
            # 导航到目标URL
            await self.navigate_to(instruction.target_url)
            
            # 等待页面加载
            await self._current_page.wait_for_load_state('networkidle', timeout=self.timeout)
            self._add_step("wait", "页面加载完成")
            
            # 提取内容
            extracted_content = await self.extract_text('body')
            
            # 记录完成步骤
            self._add_step("complete", "操作完成")
            
            return WebOperationResult(
                success=True,
                extracted_content=extracted_content,
                operation_steps=self._operation_steps,
                url=instruction.target_url,
                screenshots=[],
                error=None
            )
            
        except PlaywrightTimeoutError as e:
            logger.error(f"操作超时: {e}")
            self._add_step("timeout", f"操作超时: {str(e)}")
            
            return WebOperationResult(
                success=False,
                extracted_content="",
                operation_steps=self._operation_steps,
                url=instruction.target_url,
                screenshots=[],
                error=f"操作超时: {str(e)}"
            )
            
        except Exception as e:
            logger.error(f"操作失败: {e}")
            self._add_step("error", f"操作失败: {str(e)}")
            
            return WebOperationResult(
                success=False,
                extracted_content="",
                operation_steps=self._operation_steps,
                url=instruction.target_url,
                screenshots=[],
                error=str(e)
            )
        
        finally:
            # 清理页面
            if self._current_page:
                try:
                    await self._current_page.close()
                except Exception as e:
                    logger.error(f"关闭页面失败: {e}")
                self._current_page = None
    
    async def navigate_to(self, url: str) -> None:
        """
        导航到指定URL
        
        Args:
            url: 目标URL
            
        需求: 4.2
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            await self._current_page.goto(url, wait_until='domcontentloaded')
            self._add_step("navigate", f"导航到: {url}")
            logger.info(f"导航到: {url}")
        except Exception as e:
            logger.error(f"导航失败: {e}")
            raise
    
    async def click(self, selector: str) -> None:
        """
        点击元素
        
        Args:
            selector: CSS选择器
            
        需求: 4.2
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            await self._current_page.click(selector)
            self._add_step("click", f"点击元素: {selector}")
            logger.info(f"点击元素: {selector}")
        except Exception as e:
            logger.error(f"点击失败: {e}")
            raise
    
    async def type(self, selector: str, text: str) -> None:
        """
        输入文本
        
        Args:
            selector: CSS选择器
            text: 输入文本
            
        需求: 4.2
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            await self._current_page.fill(selector, text)
            self._add_step("type", f"输入文本到 {selector}: {text}")
            logger.info(f"输入文本到 {selector}")
        except Exception as e:
            logger.error(f"输入失败: {e}")
            raise
    
    async def scroll(self, direction: str = 'down', amount: int = 500) -> None:
        """
        滚动页面
        
        Args:
            direction: 滚动方向 ('up' 或 'down')
            amount: 滚动距离（像素）
            
        需求: 4.2
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            if direction == 'down':
                await self._current_page.evaluate(f"window.scrollBy(0, {amount})")
            else:
                await self._current_page.evaluate(f"window.scrollBy(0, -{amount})")
            
            self._add_step("scroll", f"滚动页面: {direction} {amount}px")
            logger.info(f"滚动页面: {direction} {amount}px")
        except Exception as e:
            logger.error(f"滚动失败: {e}")
            raise
    
    async def extract_text(self, selector: str = 'body') -> str:
        """
        提取文本内容
        
        Args:
            selector: CSS选择器
            
        Returns:
            str: 提取的文本
            
        需求: 4.3, 4.4
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            element = await self._current_page.query_selector(selector)
            if element:
                text = await element.inner_text()
                self._add_step("extract", f"提取文本: {len(text)} 字符")
                logger.info(f"提取文本: {len(text)} 字符")
                return text
            else:
                logger.warning(f"未找到元素: {selector}")
                return ""
        except Exception as e:
            logger.error(f"提取文本失败: {e}")
            raise
    
    async def extract_structured_data(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        提取结构化数据
        
        Args:
            schema: 数据结构定义
            
        Returns:
            Dict: 提取的结构化数据
            
        需求: 4.4
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            result = {}
            
            for field, selector in schema.items():
                element = await self._current_page.query_selector(selector)
                if element:
                    result[field] = await element.inner_text()
                else:
                    result[field] = None
            
            self._add_step("extract_structured", f"提取结构化数据: {len(result)} 个字段")
            logger.info(f"提取结构化数据: {len(result)} 个字段")
            
            return result
        except Exception as e:
            logger.error(f"提取结构化数据失败: {e}")
            raise
    
    async def take_screenshot(self, path: Optional[str] = None) -> str:
        """
        截图
        
        Args:
            path: 保存路径（可选）
            
        Returns:
            str: 截图路径或base64编码
            
        需求: 4.5
        """
        if not self._current_page:
            raise RuntimeError("页面未初始化")
        
        try:
            if path:
                await self._current_page.screenshot(path=path)
                self._add_step("screenshot", f"截图保存到: {path}")
                logger.info(f"截图保存到: {path}")
                return path
            else:
                screenshot_bytes = await self._current_page.screenshot()
                import base64
                screenshot_base64 = base64.b64encode(screenshot_bytes).decode()
                self._add_step("screenshot", "截图完成（base64）")
                logger.info("截图完成（base64）")
                return screenshot_base64
        except Exception as e:
            logger.error(f"截图失败: {e}")
            raise
    
    def get_operation_progress(self) -> OperationProgress:
        """
        获取操作进度
        
        Returns:
            OperationProgress: 操作进度
            
        需求: 4.5
        """
        if not self._operation_steps:
            return OperationProgress(
                current_step="未开始",
                completed_steps=0,
                total_steps=0,
                status=OperationStatus.RUNNING
            )
        
        # 确定状态
        last_step = self._operation_steps[-1]
        if last_step.action == "complete":
            status = OperationStatus.COMPLETED
        elif last_step.action == "timeout":
            status = OperationStatus.TIMEOUT
        elif last_step.action == "error":
            status = OperationStatus.FAILED
        elif self._is_cancelled:
            status = OperationStatus.CANCELLED
        else:
            status = OperationStatus.RUNNING
        
        return OperationProgress(
            current_step=last_step.description,
            completed_steps=len(self._operation_steps),
            total_steps=len(self._operation_steps) + 1,  # 估计还有1步
            status=status
        )
    
    async def cancel_operation(self) -> None:
        """
        取消操作
        
        需求: 4.6
        """
        self._is_cancelled = True
        self._add_step("cancel", "操作已取消")
        logger.info("操作已取消")
        
        if self._current_page:
            try:
                await self._current_page.close()
            except Exception as e:
                logger.error(f"关闭页面失败: {e}")
            self._current_page = None
    
    def _add_step(self, action: str, description: str) -> None:
        """
        添加操作步骤
        
        Args:
            action: 操作类型
            description: 操作描述
        """
        step = OperationStep(action=action, description=description)
        self._operation_steps.append(step)
        logger.debug(f"操作步骤: {action} - {description}")


# 全局Playwright MCP实例（可选）
_playwright_mcp_instance: Optional[PlaywrightMCP] = None


async def get_playwright_mcp() -> PlaywrightMCP:
    """
    获取Playwright MCP实例（单例模式）
    
    Returns:
        PlaywrightMCP: Playwright MCP实例
    """
    global _playwright_mcp_instance
    
    if _playwright_mcp_instance is None:
        _playwright_mcp_instance = PlaywrightMCP(
            timeout=settings.playwright_timeout,
            max_instances=settings.playwright_max_instances
        )
        await _playwright_mcp_instance._start_browser()
    
    return _playwright_mcp_instance


async def close_playwright_mcp() -> None:
    """关闭全局Playwright MCP实例"""
    global _playwright_mcp_instance
    
    if _playwright_mcp_instance is not None:
        await _playwright_mcp_instance._stop_browser()
        _playwright_mcp_instance = None
