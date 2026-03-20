"""
Query Agent服务
需求: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 6.1, 6.2, 6.3, 6.4

实现多层检索策略和答案生成
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

from app.services.retrieval import RetrievalService
from app.services.llm_client import LLMClient, LLMProvider
from app.services.web_search import WebSearchService
from app.services.playwright_mcp import PlaywrightMCP, OperationInstruction
from app.config import settings


logger = logging.getLogger(__name__)


class RetrievalMethod(str, Enum):
    """检索方法枚举"""
    KNOWLEDGE_BASE = "knowledge_base"
    WEB_SEARCH = "web_search"
    PLAYWRIGHT = "playwright"
    NONE = "none"


class Source:
    """答案来源"""
    
    def __init__(
        self,
        type: str,
        title: str,
        url: str,
        snippet: str,
        relevance: float = 0.0
    ):
        self.type = type
        self.title = title
        self.url = url
        self.snippet = snippet
        self.relevance = relevance
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'type': self.type,
            'title': self.title,
            'url': self.url,
            'snippet': self.snippet,
            'relevance': self.relevance
        }


class Answer:
    """答案对象"""
    
    def __init__(
        self,
        content: str,
        sources: List[Source],
        confidence: float,
        retrieval_method: RetrievalMethod,
        query: str,
        timestamp: Optional[datetime] = None
    ):
        self.content = content
        self.sources = sources
        self.confidence = confidence
        self.retrieval_method = retrieval_method
        self.query = query
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'content': self.content,
            'sources': [source.to_dict() for source in self.sources],
            'confidence': self.confidence,
            'retrieval_method': self.retrieval_method.value,
            'query': self.query,
            'timestamp': self.timestamp.isoformat()
        }


class QueryAgent:
    """
    Query Agent
    协调多层检索策略，生成最终答案
    """
    
    def __init__(
        self,
        retrieval_service: RetrievalService,
        relevance_threshold: float = 0.5,
        llm_client: Optional[LLMClient] = None,
        web_search_service: Optional[WebSearchService] = None,
        playwright_mcp: Optional[PlaywrightMCP] = None
    ):
        """
        初始化Query Agent
        
        Args:
            retrieval_service: 检索服务实例
            relevance_threshold: 相关度阈值
            llm_client: LLM客户端实例（可选）
            web_search_service: 网络搜索服务实例（可选）
            playwright_mcp: Playwright MCP实例（可选）
        """
        self.retrieval_service = retrieval_service
        self.relevance_threshold = relevance_threshold
        self.llm_client = llm_client
        self.llm_enabled = settings.llm_enabled and llm_client is not None
        self.web_search_service = web_search_service
        self.web_search_enabled = settings.web_search_enabled and web_search_service is not None
        self.playwright_mcp = playwright_mcp
        self.playwright_enabled = playwright_mcp is not None
    
    async def answer_query(
        self,
        query: str,
        user_id: Optional[str] = None,
        source_types: Optional[List[str]] = None
    ) -> Answer:
        """
        回答用户查询
        实现多层检索策略
        
        Args:
            query: 用户查询
            user_id: 用户ID（可选）
            source_types: 信息源类型筛选（可选）: ['crawler', 'web_search']
            
        Returns:
            Answer: 答案对象
            
        需求: 3.1, 3.3, 3.5, 8.5
        """
        if not query or not query.strip():
            return self._create_empty_answer(query)
        
        logger.info(f"处理查询: {query}, 信息源筛选: {source_types}")
        
        # 第一层：知识库检索
        kb_results = await self._search_knowledge_base(query, source_types=source_types)
        
        if kb_results and kb_results[0]['score'] >= self.relevance_threshold:
            logger.info(f"知识库检索成功，最高分数: {kb_results[0]['score']}")
            return await self._generate_answer_from_kb(query, kb_results)
        
        # 如果指定了source_types，只检索知识库，不进行其他尝试
        if source_types:
            logger.info(f"指定了信息源类型 {source_types}，只检索知识库")
            # 即使分数不够，也返回知识库结果（如果有的话）
            if kb_results:
                return await self._generate_answer_from_kb(query, kb_results)
            else:
                return self._create_no_answer_response(query)
        
        # 第二层：网络搜索（如果知识库没有找到满意结果且未指定source_types）
        logger.info("知识库结果不满意，尝试网络搜索")
        web_results = await self._search_web(query)
        
        if web_results:
            logger.info(f"网络搜索成功，找到 {len(web_results)} 个结果")
            return await self._generate_answer_from_web(query, web_results)
        
        # 第三层：Playwright自动化操作（如果网络搜索也没有结果）
        logger.info("网络搜索无结果，尝试Playwright自动化")
        playwright_result = await self._automate_web_operation(query)
        
        if playwright_result and playwright_result.get('success'):
            logger.info("Playwright操作成功")
            return await self._generate_answer_from_playwright(query, playwright_result)
        
        # 无法找到答案
        logger.warning(f"无法找到答案: {query}")
        return self._create_no_answer_response(query)
    
    async def _search_knowledge_base(self, query: str, source_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        从知识库检索
        
        Args:
            query: 查询字符串
            source_types: 信息源类型筛选（可选）
            
        Returns:
            List[Dict]: 检索结果
            
        需求: 3.1, 8.5
        """
        try:
            # 使用向量检索（如果启用）
            if settings.vector_search_enabled:
                results = await self.retrieval_service.search_with_vector(
                    query=query,
                    top_k=settings.retrieval_top_k,
                    use_rerank=True,
                    filter_expired=True,
                    source_types=source_types
                )
            else:
                # 使用关键词检索
                results = self.retrieval_service.search(
                    query=query,
                    top_k=settings.retrieval_top_k,
                    use_vector=False,
                    filter_expired=True,
                    source_types=source_types
                )
            
            return results
            
        except Exception as e:
            logger.error(f"知识库检索失败: {e}")
            return []
    
    async def _search_web(self, query: str) -> List[Dict[str, Any]]:
        """
        网络搜索
        
        Args:
            query: 查询字符串
            
        Returns:
            List[Dict]: 搜索结果
            
        需求: 3.3, 8.3
        """
        if not self.web_search_enabled or not self.web_search_service:
            logger.info("网络搜索功能未启用")
            return []
        
        try:
            # 使用网络搜索服务
            results = await self.web_search_service.search(
                query=query,
                max_results=settings.web_search_max_results
            )
            
            # 自动保存搜索结果到知识库
            if results:
                try:
                    kb_service = self.retrieval_service.kb_service
                    saved_ids = await self.web_search_service.save_search_results_to_kb(
                        results=results,
                        kb_service=kb_service,
                        query=query
                    )
                    logger.info(f"已将 {len(saved_ids)} 个网络搜索结果保存到知识库")
                except Exception as e:
                    logger.error(f"保存网络搜索结果到知识库失败: {e}")
            
            # 转换为统一格式
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'title': result.title,
                    'url': result.url,
                    'snippet': result.snippet,
                    'score': result.score,
                    'domain': result.domain
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"网络搜索失败: {e}")
            return []
    
    async def _automate_web_operation(self, query: str) -> Optional[Dict[str, Any]]:
        """
        使用Playwright自动化网页操作
        
        Args:
            query: 查询字符串
            
        Returns:
            Optional[Dict]: 操作结果
            
        需求: 3.5, 4.1, 4.2
        """
        if not self.playwright_enabled or not self.playwright_mcp:
            logger.info("Playwright自动化功能未启用")
            return None
        
        try:
            # 推断目标URL（简单实现，实际可以更智能）
            target_url = self._infer_target_url(query)
            if not target_url:
                logger.info("无法推断目标URL")
                return None
            
            # 创建操作指令
            instruction = OperationInstruction(
                target_url=target_url,
                goal=query,
                steps=[],
                max_duration=30
            )
            
            # 执行操作
            result = await self.playwright_mcp.execute_operation(instruction)
            
            if result.success:
                return result.to_dict()
            else:
                logger.error(f"Playwright操作失败: {result.error}")
                return None
            
        except Exception as e:
            logger.error(f"Playwright自动化失败: {e}")
            return None
    
    def _infer_target_url(self, query: str) -> Optional[str]:
        """
        推断目标URL
        
        Args:
            query: 查询字符串
            
        Returns:
            Optional[str]: 目标URL
        """
        # 简单实现：根据关键词推断
        # 实际应用中可以使用更智能的方法
        
        # 示例：如果查询包含"教务系统"，返回教务系统URL
        if "教务" in query or "选课" in query:
            return "https://jwc.example.edu.cn"
        elif "图书馆" in query:
            return "https://lib.example.edu.cn"
        elif "学工" in query or "奖学金" in query:
            return "https://xgb.example.edu.cn"
        
        # 默认返回None
        return None
    
    async def _generate_answer_from_kb(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> Answer:
        """
        基于知识库结果生成答案
        
        Args:
            query: 查询字符串
            results: 检索结果
            
        Returns:
            Answer: 答案对象
            
        需求: 3.2, 3.4, 3.6
        """
        # 提取来源
        sources = [
            Source(
                type='document',
                title=result['title'],
                url=result['url'],
                snippet=result['snippet'],
                relevance=result['score']
            )
            for result in results[:3]  # 最多使用前3个结果
        ]
        
        # 生成答案内容
        if self.llm_enabled and self.llm_client:
            # 使用LLM生成自然语言答案
            try:
                answer_content = await self._generate_answer_with_llm(query, results)
            except Exception as e:
                logger.error(f"LLM生成答案失败，使用简单模板: {e}")
                answer_content = self._format_answer_simple(query, results)
        else:
            # 使用简单模板
            answer_content = self._format_answer_simple(query, results)
        
        # 计算置信度
        confidence = self._calculate_confidence(results)
        
        return Answer(
            content=answer_content,
            sources=sources,
            confidence=confidence,
            retrieval_method=RetrievalMethod.KNOWLEDGE_BASE,
            query=query
        )
    
    async def _generate_answer_from_web(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> Answer:
        """
        基于网络搜索结果生成答案
        
        Args:
            query: 查询字符串
            results: 搜索结果
            
        Returns:
            Answer: 答案对象
            
        需求: 3.2, 3.4, 3.6
        """
        # 提取来源
        sources = [
            Source(
                type='web',
                title=result.get('title', ''),
                url=result.get('url', ''),
                snippet=result.get('snippet', ''),
                relevance=result.get('score', 0.0)
            )
            for result in results[:3]
        ]
        
        # 生成答案内容
        if self.llm_enabled and self.llm_client:
            # 使用LLM生成自然语言答案
            try:
                answer_content = await self._generate_answer_with_llm(query, results)
            except Exception as e:
                logger.error(f"LLM生成答案失败，使用简单模板: {e}")
                answer_content = self._format_web_answer_simple(query, results)
        else:
            answer_content = self._format_web_answer_simple(query, results)
        
        return Answer(
            content=answer_content,
            sources=sources,
            confidence=0.7,  # 网络搜索置信度中等
            retrieval_method=RetrievalMethod.WEB_SEARCH,
            query=query
        )
    
    async def _generate_answer_from_playwright(
        self,
        query: str,
        result: Dict[str, Any]
    ) -> Answer:
        """
        基于Playwright操作结果生成答案
        
        Args:
            query: 查询字符串
            result: 操作结果
            
        Returns:
            Answer: 答案对象
            
        需求: 3.2, 3.4, 3.6, 6.5
        """
        # 提取来源
        sources = [
            Source(
                type='live_operation',
                title='实时网页操作结果',
                url=result.get('url', ''),
                snippet=result.get('extracted_content', '')[:200],
                relevance=1.0
            )
        ]
        
        # 生成答案内容
        answer_content = f"通过实时网页操作获取的信息：\n\n{result.get('extracted_content', '')}"
        
        # 添加操作步骤（如果有）
        if 'operation_steps' in result:
            answer_content += "\n\n操作步骤：\n"
            for step in result['operation_steps']:
                answer_content += f"- {step.get('description', '')}\n"
        
        return Answer(
            content=answer_content,
            sources=sources,
            confidence=0.8,  # Playwright操作置信度较高
            retrieval_method=RetrievalMethod.PLAYWRIGHT,
            query=query
        )
    
    def _format_answer_simple(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """
        简单格式化答案（不使用LLM）
        
        Args:
            query: 查询字符串
            results: 检索结果
            
        Returns:
            str: 格式化的答案
            
        需求: 6.2
        """
        if not results:
            return f"抱歉，未能找到关于\"{query}\"的相关信息。"
        
        # 使用最相关的结果
        top_result = results[0]
        
        answer = f"关于\"{query}\"的信息：\n\n"
        answer += f"{top_result['snippet']}\n\n"
        
        # 添加来源信息
        answer += f"来源：{top_result['title']}\n"
        answer += f"部门：{top_result.get('department', '未知')}\n"
        
        # 如果有多个相关结果，列出其他来源
        if len(results) > 1:
            answer += "\n其他相关信息：\n"
            for i, result in enumerate(results[1:3], 1):
                answer += f"{i}. {result['title']}\n"
        
        return answer
    
    def _format_web_answer_simple(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """
        简单格式化网络搜索答案（不使用LLM）
        
        Args:
            query: 查询字符串
            results: 搜索结果
            
        Returns:
            str: 格式化的答案
        """
        answer_content = f"根据网络搜索结果，关于\"{query}\"的信息如下：\n\n"
        for i, result in enumerate(results[:3], 1):
            answer_content += f"{i}. {result.get('title', '未知标题')}\n"
            answer_content += f"   {result.get('snippet', '无摘要')}\n\n"
        return answer_content
    
    async def _generate_answer_with_llm(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> str:
        """
        使用LLM生成自然语言答案
        
        Args:
            query: 查询字符串
            results: 检索结果
            
        Returns:
            str: LLM生成的答案
            
        需求: 3.2, 3.4
        """
        if not self.llm_client:
            raise ValueError("LLM客户端未初始化")
        
        # 构建上下文
        context = ""
        for i, result in enumerate(results[:3], 1):
            context += f"\n文档{i}：\n"
            context += f"标题：{result.get('title', '未知')}\n"
            context += f"内容：{result.get('snippet', result.get('content', ''))}\n"
            context += f"来源：{result.get('url', '未知')}\n"
            if 'department' in result:
                context += f"部门：{result['department']}\n"
        
        # 使用LLM生成答案
        answer = await self.llm_client.generate_answer(query, context)
        
        return answer
    
    def _calculate_confidence(self, results: List[Dict[str, Any]]) -> float:
        """
        计算答案置信度
        
        Args:
            results: 检索结果
            
        Returns:
            float: 置信度（0-1）
        """
        if not results:
            return 0.0
        
        # 基于最高分数和结果数量计算置信度
        top_score = results[0]['score']
        num_results = len(results)
        
        # 置信度 = 最高分数 * 0.7 + (结果数量因子) * 0.3
        result_factor = min(num_results / 5, 1.0)  # 5个结果为满分
        confidence = top_score * 0.7 + result_factor * 0.3
        
        return min(confidence, 1.0)
    
    def _create_empty_answer(self, query: str) -> Answer:
        """创建空查询的答案"""
        return Answer(
            content="请输入您的问题。",
            sources=[],
            confidence=0.0,
            retrieval_method=RetrievalMethod.NONE,
            query=query
        )
    
    def _create_no_answer_response(self, query: str) -> Answer:
        """
        创建无法回答的响应
        
        需求: 3.1
        """
        content = (
            f"抱歉，未能找到关于\"{query}\"的相关信息。\n\n"
            "建议您：\n"
            "1. 尝试使用不同的关键词重新提问\n"
            "2. 直接联系相关学院或部门咨询\n"
            "3. 访问学校官网查看最新信息"
        )
        
        return Answer(
            content=content,
            sources=[],
            confidence=0.0,
            retrieval_method=RetrievalMethod.NONE,
            query=query
        )
    
    def format_answer(self, answer: Answer) -> str:
        """
        格式化答案为字符串
        
        Args:
            answer: 答案对象
            
        Returns:
            str: 格式化的答案字符串
            
        需求: 6.2, 6.3, 6.4
        """
        output = f"【回答】\n{answer.content}\n\n"
        
        # 添加来源信息
        if answer.sources:
            output += "【信息来源】\n"
            for i, source in enumerate(answer.sources, 1):
                output += f"{i}. {source.title}\n"
                output += f"   类型: {source.type}\n"
                output += f"   链接: {source.url}\n"
                if source.snippet:
                    output += f"   摘要: {source.snippet[:100]}...\n"
                output += "\n"
        
        # 添加元信息
        output += f"【检索方式】{answer.retrieval_method.value}\n"
        output += f"【置信度】{answer.confidence:.2f}\n"
        output += f"【时间】{answer.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        return output
