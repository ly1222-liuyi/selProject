"""
网络搜索服务
需求: 3.3, 3.4

支持多种搜索引擎：
- SearXNG: 开源元搜索引擎
- Tavily: AI搜索API

使用BM25算法进行搜索结果重排序，提高相关度
"""

import logging
import math
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime
import httpx
import jieba

from app.config import settings


logger = logging.getLogger(__name__)


# ============================================================================
# BM25 相关度计算
# ============================================================================

class BM25Ranker:
    """
    BM25 (Best Matching 25) 相关度排序器
    
    BM25是一种基于概率的信息检索模型，用于计算查询与文档的相关度。
    它考虑了词频(TF)、逆文档频率(IDF)和文档长度归一化。
    
    参数:
    - k1: 词频饱和参数，控制词频的影响程度 (默认1.5)
    - b: 文档长度归一化参数 (默认0.75)
    """
    
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus_size = 0
        self.avgdl = 0
        self.doc_freqs = {}  # 词的文档频率
        self.doc_lens = []   # 每个文档的长度
        self.tokenized_corpus = []
    
    def _tokenize(self, text: str) -> List[str]:
        """
        对文本进行分词
        支持中文（使用jieba）和英文（空格分词）
        """
        if not text:
            return []
        
        # 使用jieba进行中文分词，同时处理英文
        tokens = list(jieba.cut(text.lower()))
        # 过滤空白和单字符（除了有意义的中文字符）
        tokens = [t.strip() for t in tokens if t.strip() and (len(t) > 1 or '\u4e00' <= t <= '\u9fff')]
        return tokens
    
    def fit(self, corpus: List[str]):
        """
        拟合语料库，计算IDF等统计信息
        
        Args:
            corpus: 文档列表（每个文档是一个字符串）
        """
        self.corpus_size = len(corpus)
        if self.corpus_size == 0:
            return
        
        self.tokenized_corpus = [self._tokenize(doc) for doc in corpus]
        self.doc_lens = [len(doc) for doc in self.tokenized_corpus]
        self.avgdl = sum(self.doc_lens) / self.corpus_size if self.corpus_size > 0 else 0
        
        # 计算每个词的文档频率
        self.doc_freqs = {}
        for doc in self.tokenized_corpus:
            unique_terms = set(doc)
            for term in unique_terms:
                self.doc_freqs[term] = self.doc_freqs.get(term, 0) + 1
    
    def _idf(self, term: str) -> float:
        """
        计算词的IDF值
        使用BM25的IDF公式: log((N - n + 0.5) / (n + 0.5) + 1)
        """
        n = self.doc_freqs.get(term, 0)
        return math.log((self.corpus_size - n + 0.5) / (n + 0.5) + 1)
    
    def score(self, query: str, doc_idx: int) -> float:
        """
        计算查询与指定文档的BM25分数
        
        Args:
            query: 查询字符串
            doc_idx: 文档索引
            
        Returns:
            BM25分数
        """
        if doc_idx >= len(self.tokenized_corpus):
            return 0.0
        
        query_terms = self._tokenize(query)
        doc = self.tokenized_corpus[doc_idx]
        doc_len = self.doc_lens[doc_idx]
        
        if doc_len == 0:
            return 0.0
        
        score = 0.0
        
        # 计算词频
        term_freqs = {}
        for term in doc:
            term_freqs[term] = term_freqs.get(term, 0) + 1
        
        for term in query_terms:
            if term not in term_freqs:
                continue
            
            tf = term_freqs[term]
            idf = self._idf(term)
            
            # BM25公式
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
            score += idf * numerator / denominator
        
        return score
    
    def get_scores(self, query: str) -> List[float]:
        """
        计算查询与所有文档的BM25分数
        
        Args:
            query: 查询字符串
            
        Returns:
            分数列表
        """
        return [self.score(query, i) for i in range(self.corpus_size)]
    
    def rank(self, query: str, top_k: Optional[int] = None) -> List[tuple]:
        """
        对文档进行排序
        
        Args:
            query: 查询字符串
            top_k: 返回前k个结果
            
        Returns:
            [(doc_idx, score), ...] 按分数降序排列
        """
        scores = self.get_scores(query)
        indexed_scores = [(i, s) for i, s in enumerate(scores)]
        indexed_scores.sort(key=lambda x: x[1], reverse=True)
        
        if top_k:
            return indexed_scores[:top_k]
        return indexed_scores


def calculate_bm25_scores(query: str, documents: List[Dict[str, str]]) -> List[float]:
    """
    计算查询与文档列表的BM25分数
    
    Args:
        query: 查询字符串
        documents: 文档列表，每个文档包含 'title' 和 'snippet' 字段
        
    Returns:
        BM25分数列表
    """
    # 构建语料库：将标题和摘要合并
    corpus = []
    for doc in documents:
        text = f"{doc.get('title', '')} {doc.get('snippet', '')}"
        corpus.append(text)
    
    if not corpus:
        return []
    
    # 创建BM25排序器并计算分数
    ranker = BM25Ranker(k1=1.5, b=0.75)
    ranker.fit(corpus)
    scores = ranker.get_scores(query)
    
    return scores


class SearchProvider(str, Enum):
    """搜索引擎提供商"""
    SEARXNG = "searxng"
    TAVILY = "tavily"


class WebSearchResult:
    """网络搜索结果"""
    
    def __init__(
        self,
        title: str,
        url: str,
        snippet: str,
        score: float = 0.0,
        publish_date: Optional[datetime] = None,
        domain: Optional[str] = None
    ):
        self.title = title
        self.url = url
        self.snippet = snippet
        self.score = score
        self.publish_date = publish_date
        self.domain = domain
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            'title': self.title,
            'url': self.url,
            'snippet': self.snippet,
            'score': self.score,
        }
        if self.publish_date:
            result['publish_date'] = self.publish_date.isoformat()
        if self.domain:
            result['domain'] = self.domain
        return result


class WebSearchService:
    """
    网络搜索服务
    支持SearXNG和Tavily搜索引擎
    """
    
    def __init__(
        self,
        provider: Optional[SearchProvider] = None,
        searxng_base_url: Optional[str] = None,
        tavily_api_key: Optional[str] = None
    ):
        """
        初始化网络搜索服务
        
        Args:
            provider: 搜索引擎提供商
            searxng_base_url: SearXNG基础URL
            tavily_api_key: Tavily API密钥
        """
        self.provider = provider or SearchProvider(settings.web_search_provider)
        self.searxng_base_url = searxng_base_url or settings.searxng_base_url
        self.tavily_api_key = tavily_api_key or settings.tavily_api_key
        
        # 创建HTTP客户端
        self.client = httpx.AsyncClient(timeout=30.0)
        
        logger.info(f"初始化网络搜索服务，提供商: {self.provider}")

    def _contains_japanese(self, text: str) -> bool:
        """检查文本是否包含日文（平假名或片假名）"""
        import re
        if not text:
            return False
        # 平假名: \u3040-\u309f, 片假名: \u30a0-\u30ff
        jp_pattern = re.compile(r'[\u3040-\u309f\u30a0-\u30ff]')
        return bool(jp_pattern.search(text))

    def _is_chinese_query(self, query: str) -> bool:
        """检查查询是否包含中文字符"""
        import re
        if not query:
            return False
        # 基本汉字范围
        cn_pattern = re.compile(r'[\u4e00-\u9fff]')
        return bool(cn_pattern.search(query))
    
    def _tokenize(self, text: str) -> List[str]:
        """对文本进行分词"""
        import jieba
        if not text:
            return []
        # 使用jieba进行中文分词
        tokens = list(jieba.cut(text.lower()))
        # 过滤空白和单字符（除了有意义的中文字符）
        tokens = [t.strip() for t in tokens if t.strip() and (len(t) > 1 or '\u4e00' <= t <= '\u9fff')]
        return tokens

    async def search(
        self,
        query: str,
        max_results: int = 10,
        language: str = "zh",
        region: Optional[str] = None
    ) -> List[WebSearchResult]:
        """
        执行网络搜索
        
        Args:
            query: 搜索查询
            max_results: 最大结果数
            language: 语言（zh/en）
            region: 地区
            
        Returns:
            List[WebSearchResult]: 搜索结果列表
            
        需求: 3.3, 3.4
        """
        if not query or not query.strip():
            logger.warning("搜索查询为空")
            raise ValueError("搜索查询不能为空")
        
        if self.provider == SearchProvider.SEARXNG:
            return await self._search_searxng(query, max_results, language)
        elif self.provider == SearchProvider.TAVILY:
            return await self._search_tavily(query, max_results)
        else:
            raise ValueError(f"不支持的搜索引擎: {self.provider}")
    
    async def _search_searxng(
        self,
        query: str,
        max_results: int,
        language: str
    ) -> List[WebSearchResult]:
        """
        使用SearXNG搜索，并用BM25算法重新排序结果
        
        Args:
            query: 搜索查询
            max_results: 最大结果数
            language: 语言
            
        Returns:
            List[WebSearchResult]: 搜索结果
        """
        if not self.searxng_base_url:
            logger.error("SearXNG基础URL未配置")
            raise ValueError("SearXNG基础URL未配置，请在系统设置中配置")
        
        try:
            # 构建请求参数 - 获取更多结果用于BM25重排序
            fetch_count = max(max_results * 3, 30)  # 获取3倍结果用于重排序
            params = {
                'q': query,
                'format': 'json',
                'language': language,
                'pageno': 1,
                'safesearch': 0,
                'time_range': '',
            }
            
            # 发送请求
            url = f"{self.searxng_base_url}/search"
            logger.info(f"SearXNG搜索: {query}, URL: {url}")
            
            response = await self.client.get(url, params=params)
            
            # 检查HTTP状态码
            if response.status_code == 403:
                error_msg = (
                    "SearXNG返回403 Forbidden错误。\n"
                    "可能原因：\n"
                    "1. SearXNG的JSON API未启用，请在SearXNG的settings.yml中设置 search.formats: ['html', 'json']\n"
                    "2. SearXNG配置了访问限制\n"
                    "3. 请求被防火墙或代理拦截"
                )
                logger.error(error_msg)
                raise ValueError(error_msg)
            elif response.status_code == 404:
                error_msg = f"SearXNG搜索接口不存在，请检查URL是否正确: {url}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            elif response.status_code >= 400:
                error_msg = f"SearXNG返回错误: HTTP {response.status_code}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if not results:
                logger.info("SearXNG未返回任何结果")
                return []
            
            # 准备文档列表用于BM25计算
            documents = []
            for item in results[:fetch_count]:
                documents.append({
                    'title': item.get('title', ''),
                    'snippet': item.get('content', ''),
                    'url': item.get('url', ''),
                    'engines': item.get('engines', []),
                    'original_score': item.get('score', 0)
                })
            
            # 使用BM25计算相关度分数
            bm25_scores = calculate_bm25_scores(query, documents)
            
            # 归一化BM25分数到0-1范围
            max_bm25 = max(bm25_scores) if bm25_scores and max(bm25_scores) > 0 else 1
            normalized_bm25 = [s / max_bm25 for s in bm25_scores]
            
            # 组合分数：BM25权重0.7 + 搜索引擎原始分数权重0.2 + 位置权重0.1
            search_results = []
            for i, (doc, bm25_score) in enumerate(zip(documents, normalized_bm25)):
                # 搜索引擎质量加成
                engine_bonus = 0
                high_quality_engines = ['google', 'bing', 'duckduckgo', 'baidu']
                for engine in doc.get('engines', []):
                    if engine.lower() in high_quality_engines:
                        engine_bonus += 0.05
                engine_bonus = min(engine_bonus, 0.15)
                
                # 位置分数（越靠前越好，但权重较小）
                position_score = max(0, 1.0 - (i * 0.02))
                
                # 组合最终分数
                # 组合最终分数
                # BM25分数占主导地位(50%) -> 调整为 40%
                # 搜索引擎质量加成 (10%)
                # 原始位置 (10%)
                # + 精确/模糊匹配奖励 (大幅提升权重)
                # - 语言不匹配惩罚
                
                base_score = (
                    bm25_score * 0.4 +            # BM25相关度
                    engine_bonus +                # 搜索引擎质量
                    position_score * 0.1          # 原始位置
                )
                
                # --- 新增：相关性增强逻辑 ---
                is_cn_query = self._is_chinese_query(query)
                has_jp_content = self._contains_japanese(doc['title']) or self._contains_japanese(doc['snippet'])
                is_jp_domain = doc['url'].endswith('.jp') or '.jp/' in doc['url']
                
                # 1. 语言惩罚
                if is_cn_query and (has_jp_content or is_jp_domain):
                    base_score *= 0.1
                
                # 2. 匹配奖励 (精确 + 模糊)
                query_tokens = self._tokenize(query)
                title_tokens = self._tokenize(doc['title'])
                snippet_tokens = self._tokenize(doc['snippet'])
                
                # 计算token重叠率
                if query_tokens:
                    # 标题中的token覆盖率
                    title_overlap = sum(1 for t in query_tokens if t in doc['title'].lower()) / len(query_tokens)
                    # 摘要中的token覆盖率
                    snippet_overlap = sum(1 for t in query_tokens if t in doc['snippet'].lower()) / len(query_tokens)
                    
                    if title_overlap >= 1.0:
                        base_score += 0.4  # 所有词都在标题中（乱序也可）
                    elif title_overlap >= 0.7:
                        base_score += 0.25 # 大部分词在标题中
                    elif title_overlap > 0:
                        base_score += 0.1  # 部分词在标题中
                        
                    if snippet_overlap >= 1.0:
                        base_score += 0.2  # 所有词都在摘要中
                    elif snippet_overlap >= 0.7:
                        base_score += 0.1
                
                # 仍然保留精确连续匹配的额外微小奖励
                if query in doc['title']:
                    base_score += 0.1
                
                final_score = base_score
                
                # 确保分数在0-1范围内
                final_score = min(1.0, max(0.0, final_score))
                
                result = WebSearchResult(
                    title=doc['title'],
                    url=doc['url'],
                    snippet=doc['snippet'],
                    score=final_score,
                    domain=self._extract_domain(doc['url'])
                )
                search_results.append(result)
            
            # 按最终分数降序排序
            search_results.sort(key=lambda x: x.score, reverse=True)
            
            # 只返回前max_results个结果
            search_results = search_results[:max_results]
            
            logger.info(f"SearXNG返回 {len(search_results)} 个结果（已用BM25重排序）")
            return search_results
            
        except httpx.HTTPError as e:
            error_msg = f"SearXNG HTTP错误: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        except ValueError:
            raise
        except Exception as e:
            error_msg = f"SearXNG搜索失败: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    async def _search_tavily(
        self,
        query: str,
        max_results: int
    ) -> List[WebSearchResult]:
        """
        使用Tavily搜索，并用BM25算法重新排序结果
        
        Args:
            query: 搜索查询
            max_results: 最大结果数
            
        Returns:
            List[WebSearchResult]: 搜索结果
        """
        if not self.tavily_api_key:
            logger.error("Tavily API密钥未配置")
            raise ValueError("Tavily API密钥未配置，请在系统设置中配置")
        
        try:
            # 构建请求 - 获取更多结果用于BM25重排序
            fetch_count = max(max_results * 3, 20)
            url = "https://api.tavily.com/search"
            headers = {
                'Content-Type': 'application/json'
            }
            payload = {
                'api_key': self.tavily_api_key,
                'query': query,
                'max_results': fetch_count,
                'search_depth': 'advanced',
                'include_answer': False,
                'include_raw_content': False
            }
            
            logger.info(f"Tavily搜索: {query}")
            
            response = await self.client.post(url, json=payload, headers=headers)
            
            # 检查HTTP状态码
            if response.status_code == 401:
                error_msg = "Tavily API密钥无效，请检查系统设置中的API密钥"
                logger.error(error_msg)
                raise ValueError(error_msg)
            elif response.status_code == 429:
                error_msg = "Tavily API请求过于频繁，请稍后再试"
                logger.error(error_msg)
                raise ValueError(error_msg)
            elif response.status_code >= 400:
                error_msg = f"Tavily返回错误: HTTP {response.status_code}"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if not results:
                logger.info("Tavily未返回任何结果")
                return []
            
            # 准备文档列表用于BM25计算
            documents = []
            for item in results:
                documents.append({
                    'title': item.get('title', ''),
                    'snippet': item.get('content', ''),
                    'url': item.get('url', ''),
                    'original_score': item.get('score', 0.5)
                })
            
            # 使用BM25计算相关度分数
            bm25_scores = calculate_bm25_scores(query, documents)
            
            # 归一化BM25分数到0-1范围
            max_bm25 = max(bm25_scores) if bm25_scores and max(bm25_scores) > 0 else 1
            normalized_bm25 = [s / max_bm25 for s in bm25_scores]
            
            # 组合分数：BM25权重0.6 + Tavily原始分数权重0.4
            search_results = []
            for doc, bm25_score in zip(documents, normalized_bm25):
                original_score = doc.get('original_score', 0.5)
                
                # 组合最终分数
                base_score = bm25_score * 0.4 + original_score * 0.3
                
                # --- 新增：相关性增强逻辑 ---
                is_cn_query = self._is_chinese_query(query)
                has_jp_content = self._contains_japanese(doc['title']) or self._contains_japanese(doc['snippet'])
                is_jp_domain = doc['url'].endswith('.jp') or '.jp/' in doc['url']
                
                # 1. 语言惩罚
                if is_cn_query and (has_jp_content or is_jp_domain):
                    base_score *= 0.1
                
                # 2. 匹配奖励 (精确 + 模糊)
                query_tokens = self._tokenize(query)
                # Tavily结果没有预分词，这里简单处理
                
                if query_tokens:
                    title_lower = doc['title'].lower()
                    snippet_lower = doc['snippet'].lower()
                    
                    # 标题中的token覆盖率
                    title_overlap = sum(1 for t in query_tokens if t in title_lower) / len(query_tokens)
                    # 摘要中的token覆盖率
                    snippet_overlap = sum(1 for t in query_tokens if t in snippet_lower) / len(query_tokens)
                    
                    if title_overlap >= 1.0:
                        base_score += 0.4
                    elif title_overlap >= 0.7:
                        base_score += 0.25
                    elif title_overlap > 0:
                        base_score += 0.1
                        
                    if snippet_overlap >= 1.0:
                        base_score += 0.2
                    elif snippet_overlap >= 0.7:
                        base_score += 0.1

                # 仍然保留精确连续匹配的额外微小奖励
                if query in doc['title']:
                    base_score += 0.1

                final_score = base_score
                
                # 确保分数在0-1范围内
                final_score = min(1.0, max(0.0, final_score))
                
                result = WebSearchResult(
                    title=doc['title'],
                    url=doc['url'],
                    snippet=doc['snippet'],
                    score=final_score,
                    domain=self._extract_domain(doc['url'])
                )
                search_results.append(result)
            
            # 按最终分数降序排序
            search_results.sort(key=lambda x: x.score, reverse=True)
            
            # 只返回前max_results个结果
            search_results = search_results[:max_results]
            
            logger.info(f"Tavily返回 {len(search_results)} 个结果（已用BM25重排序）")
            return search_results
            
        except httpx.HTTPError as e:
            error_msg = f"Tavily HTTP错误: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        except ValueError:
            raise
        except Exception as e:
            error_msg = f"Tavily搜索失败: {e}"
            logger.error(error_msg)
            raise ValueError(error_msg)
    
    def _extract_domain(self, url: str) -> str:
        """
        从URL提取域名
        
        Args:
            url: URL字符串
            
        Returns:
            str: 域名
        """
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except Exception:
            return ""
    
    def filter_results(
        self,
        results: List[WebSearchResult],
        min_score: float = 0.0,
        domains: Optional[List[str]] = None
    ) -> List[WebSearchResult]:
        """
        过滤搜索结果
        
        Args:
            results: 搜索结果列表
            min_score: 最小分数
            domains: 允许的域名列表
            
        Returns:
            List[WebSearchResult]: 过滤后的结果
            
        需求: 3.4
        """
        filtered = []
        
        for result in results:
            # 分数过滤
            if result.score < min_score:
                continue
            
            # 域名过滤
            if domains and result.domain not in domains:
                continue
            
            filtered.append(result)
        
        return filtered
    
    async def close(self):
        """关闭HTTP客户端"""
        await self.client.aclose()
    
    async def save_search_results_to_kb(
        self,
        results: List[WebSearchResult],
        kb_service,
        query: Optional[str] = None
    ) -> List[str]:
        """
        将网络搜索结果保存到知识库
        
        Args:
            results: 搜索结果列表
            kb_service: 知识库服务实例
            query: 原始查询（可选，用于生成标题）
            
        Returns:
            List[str]: 保存的文档ID列表
            
        需求: 8.3
        """
        from app.schemas.policy_document import PolicyDocumentCreate
        
        doc_ids = []
        
        for result in results:
            try:
                # 检查URL是否已存在
                existing_doc = kb_service.get_document_by_url(result.url)
                if existing_doc:
                    logger.info(f"文档已存在，跳过: {result.url}")
                    continue
                
                # 创建文档
                doc_data = PolicyDocumentCreate(
                    title=result.title or f"网络搜索结果: {query or 'Unknown'}",
                    content=result.snippet,
                    source_url=result.url,
                    source_department=result.domain,
                    source_type='web_search',  # 网络搜索的文档
                    publish_date=result.publish_date,
                    tags=['web_search', query] if query else ['web_search']
                )
                
                # 保存到知识库
                doc_id = kb_service.save_document(doc_data)
                doc_ids.append(doc_id)
                logger.info(f"保存网络搜索结果到知识库: {result.url}")
                
            except Exception as e:
                logger.error(f"保存网络搜索结果失败 {result.url}: {e}")
                continue
        
        logger.info(f"共保存 {len(doc_ids)} 个网络搜索结果到知识库")
        return doc_ids
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.close()
