"""
Playwright MCP服务使用示例
演示如何使用Playwright MCP进行自动化网页操作
"""

import asyncio
from app.services.playwright_mcp import (
    PlaywrightMCP,
    OperationInstruction
)


async def example_basic_operation():
    """基本操作示例"""
    print("=== 基本操作示例 ===\n")
    
    # 创建Playwright MCP实例
    async with PlaywrightMCP(timeout=30000) as playwright_mcp:
        # 创建操作指令
        instruction = OperationInstruction(
            target_url="https://example.com",
            goal="获取页面标题和内容",
            steps=[],
            max_duration=30
        )
        
        # 执行操作
        result = await playwright_mcp.execute_operation(instruction)
        
        # 打印结果
        print(f"操作成功: {result.success}")
        print(f"提取内容长度: {len(result.extracted_content)} 字符")
        print(f"操作步骤数: {len(result.operation_steps)}")
        
        # 打印操作步骤
        print("\n操作步骤:")
        for i, step in enumerate(result.operation_steps, 1):
            print(f"{i}. {step.action}: {step.description}")
        
        # 打印部分内容
        if result.extracted_content:
            print(f"\n内容预览:\n{result.extracted_content[:200]}...")


async def example_with_progress_tracking():
    """带进度跟踪的操作示例"""
    print("\n=== 进度跟踪示例 ===\n")
    
    async with PlaywrightMCP(timeout=30000) as playwright_mcp:
        # 模拟多步操作
        await playwright_mcp.navigate_to("https://example.com")
        
        # 查看进度
        progress = playwright_mcp.get_operation_progress()
        print(f"当前步骤: {progress.current_step}")
        print(f"已完成步骤: {progress.completed_steps}/{progress.total_steps}")
        print(f"状态: {progress.status.value}")


async def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===\n")
    
    async with PlaywrightMCP(timeout=5000) as playwright_mcp:
        # 尝试访问不存在的页面
        instruction = OperationInstruction(
            target_url="https://nonexistent-domain-12345.com",
            goal="测试错误处理",
            steps=[],
            max_duration=5
        )
        
        result = await playwright_mcp.execute_operation(instruction)
        
        if not result.success:
            print(f"操作失败: {result.error}")
            print(f"错误步骤:")
            for step in result.operation_steps:
                if step.action in ["error", "timeout"]:
                    print(f"  - {step.description}")


async def example_with_query_agent():
    """与Query Agent集成示例"""
    print("\n=== Query Agent集成示例 ===\n")
    
    from app.services.query_agent import QueryAgent
    from app.services.retrieval import RetrievalService
    from app.database import get_db
    from app.qdrant_client import get_qdrant_client
    
    # 注意：这需要数据库和Qdrant连接
    # 在实际使用中，需要先启动相关服务
    
    try:
        # 创建服务实例
        db = next(get_db())
        qdrant_client = get_qdrant_client()
        retrieval_service = RetrievalService(db, qdrant_client)
        
        # 创建Playwright MCP
        async with PlaywrightMCP() as playwright_mcp:
            # 创建Query Agent
            agent = QueryAgent(
                retrieval_service=retrieval_service,
                playwright_mcp=playwright_mcp
            )
            
            # 执行查询（如果知识库和网络搜索都没有结果，会使用Playwright）
            answer = await agent.answer_query("教务系统登录地址")
            
            print(f"查询: {answer.query}")
            print(f"检索方式: {answer.retrieval_method.value}")
            print(f"答案: {answer.content[:200]}...")
            
            # 如果使用了Playwright，打印操作步骤
            if answer.retrieval_method.value == "playwright":
                print("\nPlaywright操作步骤:")
                for source in answer.sources:
                    if source.type == "live_operation":
                        print(f"  URL: {source.url}")
                        print(f"  内容: {source.snippet}")
    
    except Exception as e:
        print(f"示例需要数据库连接: {e}")


async def main():
    """运行所有示例"""
    # 注意：以下示例需要实际的浏览器环境
    # 在没有浏览器的环境中，这些示例会失败
    
    print("Playwright MCP服务使用示例")
    print("=" * 50)
    
    try:
        await example_basic_operation()
        await example_with_progress_tracking()
        await example_error_handling()
        # await example_with_query_agent()  # 需要数据库连接
    except Exception as e:
        print(f"\n错误: {e}")
        print("\n注意: 这些示例需要安装Playwright浏览器")
        print("运行: playwright install chromium")


if __name__ == "__main__":
    asyncio.run(main())
