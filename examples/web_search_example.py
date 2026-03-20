"""
网络搜索服务使用示例

演示如何使用WebSearchService进行网络搜索
支持SearXNG和Tavily两种搜索引擎
"""

import asyncio
from app.services.web_search import WebSearchService, SearchProvider


async def example_searxng_search():
    """SearXNG搜索示例"""
    print("=" * 60)
    print("SearXNG搜索示例")
    print("=" * 60)
    
    # 创建SearXNG搜索服务
    async with WebSearchService(
        provider=SearchProvider.SEARXNG,
        searxng_base_url="http://localhost:8080"
    ) as service:
        # 执行搜索
        query = "Python异步编程"
        print(f"\n搜索查询: {query}")
        
        results = await service.search(
            query=query,
            max_results=5,
            language="zh"
        )
        
        # 显示结果
        print(f"\n找到 {len(results)} 个结果:\n")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result.title}")
            print(f"   URL: {result.url}")
            print(f"   摘要: {result.snippet[:100]}...")
            print(f"   分数: {result.score:.2f}")
            print(f"   域名: {result.domain}")
            print()


async def example_tavily_search():
    """Tavily搜索示例"""
    print("=" * 60)
    print("Tavily搜索示例")
    print("=" * 60)
    
    # 创建Tavily搜索服务
    async with WebSearchService(
        provider=SearchProvider.TAVILY,
        tavily_api_key="your-tavily-api-key"  # 替换为实际的API密钥
    ) as service:
        # 执行搜索
        query = "人工智能最新进展"
        print(f"\n搜索查询: {query}")
        
        results = await service.search(
            query=query,
            max_results=5
        )
        
        # 显示结果
        print(f"\n找到 {len(results)} 个结果:\n")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result.title}")
            print(f"   URL: {result.url}")
            print(f"   摘要: {result.snippet[:100]}...")
            print(f"   分数: {result.score:.2f}")
            print(f"   域名: {result.domain}")
            print()


async def example_filter_results():
    """结果过滤示例"""
    print("=" * 60)
    print("结果过滤示例")
    print("=" * 60)
    
    async with WebSearchService(
        provider=SearchProvider.SEARXNG,
        searxng_base_url="http://localhost:8080"
    ) as service:
        # 执行搜索
        query = "机器学习教程"
        print(f"\n搜索查询: {query}")
        
        results = await service.search(
            query=query,
            max_results=10,
            language="zh"
        )
        
        print(f"\n原始结果数: {len(results)}")
        
        # 按分数过滤
        filtered_by_score = service.filter_results(
            results,
            min_score=0.7
        )
        print(f"分数 >= 0.7 的结果数: {len(filtered_by_score)}")
        
        # 按域名过滤
        filtered_by_domain = service.filter_results(
            results,
            domains=["github.com", "stackoverflow.com"]
        )
        print(f"来自特定域名的结果数: {len(filtered_by_domain)}")
        
        # 组合过滤
        filtered_combined = service.filter_results(
            results,
            min_score=0.6,
            domains=["github.com", "stackoverflow.com"]
        )
        print(f"组合过滤后的结果数: {len(filtered_combined)}")


async def example_compare_providers():
    """比较不同搜索引擎示例"""
    print("=" * 60)
    print("比较不同搜索引擎")
    print("=" * 60)
    
    query = "FastAPI教程"
    print(f"\n搜索查询: {query}\n")
    
    # SearXNG搜索
    print("--- SearXNG结果 ---")
    async with WebSearchService(
        provider=SearchProvider.SEARXNG,
        searxng_base_url="http://localhost:8080"
    ) as service:
        searxng_results = await service.search(query, max_results=3)
        for i, result in enumerate(searxng_results, 1):
            print(f"{i}. {result.title}")
            print(f"   {result.url}")
    
    print("\n--- Tavily结果 ---")
    # Tavily搜索
    async with WebSearchService(
        provider=SearchProvider.TAVILY,
        tavily_api_key="your-tavily-api-key"
    ) as service:
        tavily_results = await service.search(query, max_results=3)
        for i, result in enumerate(tavily_results, 1):
            print(f"{i}. {result.title}")
            print(f"   {result.url}")


async def example_error_handling():
    """错误处理示例"""
    print("=" * 60)
    print("错误处理示例")
    print("=" * 60)
    
    # 测试空查询
    print("\n1. 空查询测试")
    async with WebSearchService(
        provider=SearchProvider.SEARXNG,
        searxng_base_url="http://localhost:8080"
    ) as service:
        results = await service.search("")
        print(f"   空查询返回结果数: {len(results)}")
    
    # 测试未配置的服务
    print("\n2. 未配置服务测试")
    async with WebSearchService(
        provider=SearchProvider.SEARXNG,
        searxng_base_url=None
    ) as service:
        results = await service.search("测试")
        print(f"   未配置URL返回结果数: {len(results)}")
    
    # 测试无效API密钥
    print("\n3. 无效API密钥测试")
    async with WebSearchService(
        provider=SearchProvider.TAVILY,
        tavily_api_key=None
    ) as service:
        results = await service.search("测试")
        print(f"   无效API密钥返回结果数: {len(results)}")


async def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("网络搜索服务使用示例")
    print("=" * 60 + "\n")
    
    # 运行示例
    try:
        # 注意：这些示例需要实际的搜索引擎服务
        # SearXNG需要在localhost:8080运行
        # Tavily需要有效的API密钥
        
        # await example_searxng_search()
        # await example_tavily_search()
        # await example_filter_results()
        # await example_compare_providers()
        await example_error_handling()
        
        print("\n示例运行完成！")
        print("\n提示：")
        print("- SearXNG示例需要在localhost:8080运行SearXNG服务")
        print("- Tavily示例需要有效的API密钥")
        print("- 取消注释相应的示例函数来运行完整示例")
        
    except Exception as e:
        print(f"\n错误: {e}")
        print("\n请确保：")
        print("1. SearXNG服务正在运行（如果使用SearXNG）")
        print("2. Tavily API密钥已配置（如果使用Tavily）")
        print("3. 网络连接正常")


if __name__ == "__main__":
    asyncio.run(main())
