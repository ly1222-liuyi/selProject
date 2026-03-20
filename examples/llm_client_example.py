"""
LLM客户端使用示例
展示如何使用不同的LLM提供商
"""

import asyncio
from app.services.llm_client import LLMClient, LLMProvider, Message


async def example_openai():
    """OpenAI示例"""
    print("=== OpenAI示例 ===")
    
    async with LLMClient(
        provider=LLMProvider.OPENAI,
        api_key="your-api-key",
        model="gpt-3.5-turbo"
    ) as client:
        # 简单对话
        messages = [
            Message(role="system", content="你是一个友好的助手"),
            Message(role="user", content="你好，请介绍一下自己")
        ]
        
        response = await client.chat_completion(messages)
        print(f"回复: {response}\n")
        
        # 生成答案
        answer = await client.generate_answer(
            query="如何申请奖学金",
            context="奖学金申请流程：1. 登录学生系统 2. 填写申请表 3. 提交材料"
        )
        print(f"答案: {answer}\n")


async def example_ollama():
    """Ollama示例"""
    print("=== Ollama示例 ===")
    
    async with LLMClient(
        provider=LLMProvider.OLLAMA,
        base_url="http://localhost:11434",
        model="llama2"
    ) as client:
        # 简单对话
        messages = [
            Message(role="user", content="Hello, how are you?")
        ]
        
        response = await client.chat_completion(messages)
        print(f"回复: {response}\n")


async def example_xinference():
    """Xinference示例"""
    print("=== Xinference示例 ===")
    
    async with LLMClient(
        provider=LLMProvider.XINFERENCE,
        base_url="http://localhost:9997",
        model="qwen2-instruct"
    ) as client:
        # 生成答案
        answer = await client.generate_answer(
            query="什么是机器学习",
            context="机器学习是人工智能的一个分支，它使计算机能够从数据中学习并改进性能。"
        )
        print(f"答案: {answer}\n")


async def example_document_summarization():
    """文档总结示例"""
    print("=== 文档总结示例 ===")
    
    async with LLMClient(provider=LLMProvider.OPENAI) as client:
        documents = [
            {
                "title": "奖学金管理办法",
                "snippet": "本办法规定了奖学金的申请条件、评审流程和发放标准...",
                "url": "https://example.com/doc1"
            },
            {
                "title": "奖学金申请指南",
                "snippet": "申请奖学金需要准备以下材料：成绩单、申请表、推荐信...",
                "url": "https://example.com/doc2"
            }
        ]
        
        summary = await client.summarize_documents(
            documents=documents,
            query="如何申请奖学金"
        )
        print(f"总结: {summary}\n")


async def example_custom_system_prompt():
    """自定义系统提示词示例"""
    print("=== 自定义系统提示词示例 ===")
    
    async with LLMClient(provider=LLMProvider.OPENAI) as client:
        custom_prompt = """
        你是一个专业的校园政策解读助手。
        你的回答应该：
        1. 准确、简洁
        2. 包含具体的步骤或要求
        3. 提供相关的联系方式或链接
        4. 使用友好、专业的语气
        """
        
        answer = await client.generate_answer(
            query="如何办理休学手续",
            context="休学手续办理流程：1. 提交申请 2. 学院审批 3. 教务处备案",
            system_prompt=custom_prompt
        )
        print(f"答案: {answer}\n")


async def main():
    """主函数"""
    print("LLM客户端使用示例\n")
    print("注意：运行前请确保：")
    print("1. 已配置相应的API密钥和服务地址")
    print("2. 相应的服务正在运行（Ollama、Xinference等）")
    print("3. 已安装所有依赖\n")
    
    # 选择要运行的示例
    # await example_openai()
    # await example_ollama()
    # await example_xinference()
    # await example_document_summarization()
    # await example_custom_system_prompt()
    
    print("示例完成！")


if __name__ == "__main__":
    asyncio.run(main())
