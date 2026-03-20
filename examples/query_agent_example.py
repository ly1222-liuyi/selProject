"""
Query Agent使用示例

演示如何使用Query Agent进行智能问答
"""

import asyncio
import httpx


async def example_query_agent():
    """Query Agent基本使用示例"""
    
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        print("=" * 60)
        print("Query Agent使用示例")
        print("=" * 60)
        
        # 示例1: 基本问答
        print("\n【示例1】基本问答")
        print("-" * 60)
        
        response = await client.post(
            f"{base_url}/api/query/answer",
            json={
                "query": "如何选课",
                "user_id": "demo_user"
            }
        )
        
        if response.status_code == 200:
            answer = response.json()
            print(f"查询: {answer['query']}")
            print(f"答案: {answer['content'][:200]}...")
            print(f"置信度: {answer['confidence']:.2f}")
            print(f"检索方式: {answer['retrieval_method']}")
            print(f"来源数量: {len(answer['sources'])}")
        else:
            print(f"错误: {response.status_code} - {response.text}")
        
        # 示例2: 格式化答案
        print("\n【示例2】格式化答案")
        print("-" * 60)
        
        response = await client.get(
            f"{base_url}/api/query/format",
            params={"query": "如何申请奖学金"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(result['formatted_answer'][:500])
            print("...")
        else:
            print(f"错误: {response.status_code} - {response.text}")
        
        # 示例3: 多个查询
        print("\n【示例3】批量查询")
        print("-" * 60)
        
        queries = [
            "选课时间是什么时候",
            "如何查询成绩",
            "图书馆开放时间"
        ]
        
        for query in queries:
            response = await client.post(
                f"{base_url}/api/query/answer",
                json={"query": query}
            )
            
            if response.status_code == 200:
                answer = response.json()
                print(f"\n查询: {query}")
                print(f"置信度: {answer['confidence']:.2f}")
                print(f"检索方式: {answer['retrieval_method']}")
            else:
                print(f"\n查询: {query}")
                print(f"错误: {response.status_code}")


async def example_retrieval():
    """检索服务使用示例"""
    
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        print("\n" + "=" * 60)
        print("检索服务使用示例")
        print("=" * 60)
        
        # 示例1: 文档检索
        print("\n【示例1】文档检索")
        print("-" * 60)
        
        response = await client.post(
            f"{base_url}/api/retrieval/search",
            json={
                "query": "选课系统",
                "top_k": 3,
                "use_vector": True,
                "use_rerank": True
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"查询: {result['query']}")
            print(f"结果数量: {result['total']}")
            print(f"使用向量检索: {result['use_vector']}")
            print(f"使用rerank: {result['use_rerank']}")
            
            for i, item in enumerate(result['results'], 1):
                print(f"\n{i}. {item['title']}")
                print(f"   分数: {item['score']:.2f}")
                print(f"   部门: {item['department']}")
                print(f"   摘要: {item['snippet'][:100]}...")
        else:
            print(f"错误: {response.status_code} - {response.text}")
        
        # 示例2: 查询分析
        print("\n【示例2】查询分析")
        print("-" * 60)
        
        response = await client.get(
            f"{base_url}/api/retrieval/analyze",
            params={"query": "计算机学院的选课时间"}
        )
        
        if response.status_code == 200:
            analysis = response.json()
            print(f"原始查询: {analysis['original_query']}")
            print(f"关键词: {', '.join(analysis['keywords'])}")
            print(f"意图: {analysis['intent']}")
            print(f"部门: {analysis['department']}")
            
            if analysis['entities']:
                print("实体:")
                for entity in analysis['entities']:
                    print(f"  - {entity['type']}: {entity['value']}")
        else:
            print(f"错误: {response.status_code} - {response.text}")


async def main():
    """主函数"""
    try:
        # 运行Query Agent示例
        await example_query_agent()
        
        # 运行检索服务示例
        await example_retrieval()
        
        print("\n" + "=" * 60)
        print("示例运行完成!")
        print("=" * 60)
        
    except httpx.ConnectError:
        print("\n错误: 无法连接到服务器")
        print("请确保FastAPI应用正在运行:")
        print("  python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n错误: {e}")


if __name__ == "__main__":
    asyncio.run(main())
