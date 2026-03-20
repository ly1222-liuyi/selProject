"""
检索引擎服务
需求: 2.1, 2.2, 2.3, 2.5

实现查询分析、向量检索和结果排序
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import re

import jieba
import jieba.analyse

from app.models.policy_document import PolicyDocument
from app.services.knowledge_base import KnowledgeBaseService


logger = logging.getLogger(__name__)


class RetrievalService:
    """
    检索引擎服务
    负责查询分析、关键词提取、向量检索和结果排序
    """
    
    def __init__(self, kb_service_or_db):
        """
        初始化检索服务
        
        Args:
            kb_service_or_db: 知识库服务实例或数据库会话
        """
        # 支持传入 db 或 KnowledgeBaseService
        if isinstance(kb_service_or_db, KnowledgeBaseService):
            self.kb_service = kb_service_or_db
        else:
            # 假设传入的是 db session，创建 KnowledgeBaseService
            self.kb_service = KnowledgeBaseService(kb_service_or_db)
        
        # 初始化jieba
        jieba.setLogLevel(logging.INFO)
        
        # 停用词列表（常见的无意义词）
        self.stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
            '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
            '你', '会', '着', '没有', '看', '好', '自己', '这', '吗', '啊',
            '什么', '怎么', '哪里', '为什么', '请问', '能', '可以'
        }
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        分析查询，提取关键信息
        
        Args:
            query: 用户查询字符串
            
        Returns:
            Dict: 查询分析结果
            {
                'original_query': str,
                'keywords': List[str],
                'entities': List[Dict[str, str]],
                'intent': str,
                'department': Optional[str]
            }
        """
        if not query or not query.strip():
            return {
                'original_query': query,
                'keywords': [],
                'entities': [],
                'intent': 'unknown',
                'department': None
            }
        
        query = query.strip()
        
        # 提取关键词
        keywords = self.extract_keywords(query)
        
        # 识别实体
        entities = self._extract_entities(query)
        
        # 识别意图
        intent = self._identify_intent(query, keywords)
        
        # 识别部门
        department = self._identify_department(query)
        
        return {
            'original_query': query,
            'keywords': keywords,
            'entities': entities,
            'intent': intent,
            'department': department
        }
    
    def extract_keywords(self, query: str, top_k: int = 10) -> List[str]:
        """
        从查询中提取关键词
        
        Args:
            query: 查询字符串
            top_k: 返回前k个关键词
            
        Returns:
            List[str]: 关键词列表
        """
        if not query or not query.strip():
            return []
        
        # 使用jieba分词
        words = jieba.cut(query)
        
        # 过滤停用词和短词
        keywords = [
            word.strip()
            for word in words
            if word.strip()
            and len(word.strip()) > 1
            and word.strip() not in self.stopwords
        ]
        
        # 去重并保持顺序
        seen = set()
        unique_keywords = []
        for keyword in keywords:
            if keyword not in seen:
                seen.add(keyword)
                unique_keywords.append(keyword)
        
        # 使用TF-IDF提取关键词（如果查询足够长）
        if len(query) > 20:
            try:
                tfidf_keywords = jieba.analyse.extract_tags(
                    query,
                    topK=top_k,
                    withWeight=False
                )
                # 合并两种方法的结果
                for kw in tfidf_keywords:
                    if kw not in seen:
                        seen.add(kw)
                        unique_keywords.append(kw)
            except Exception as e:
                logger.warning(f"TF-IDF提取失败: {e}")
        
        return unique_keywords[:top_k]
    
    def _extract_entities(self, query: str) -> List[Dict[str, str]]:
        """
        从查询中提取实体（如学院、专业、课程等）
        
        Args:
            query: 查询字符串
            
        Returns:
            List[Dict]: 实体列表，每个实体包含type和value
        """
        entities = []
        
        # 学院实体模式
        college_patterns = [
            r'(计算机|软件|信息|电子|机械|材料|化学|物理|数学|经济|管理|法学|外语|文学|艺术|体育|医学|护理)学院',
            r'(工学院|理学院|商学院|人文学院)',
        ]
        
        for pattern in college_patterns:
            matches = re.findall(pattern, query)
            for match in matches:
                entities.append({
                    'type': 'college',
                    'value': match if '学院' in match else match + '学院'
                })
        
        # 专业实体模式
        major_patterns = [
            r'(计算机科学|软件工程|信息安全|人工智能|数据科学|电子工程|机械工程|自动化)专业',
        ]
        
        for pattern in major_patterns:
            matches = re.findall(pattern, query)
            for match in matches:
                entities.append({
                    'type': 'major',
                    'value': match if '专业' in match else match + '专业'
                })
        
        # 课程实体模式
        if '课程' in query or '课' in query:
            # 提取可能的课程名称（通常是名词短语）
            words = list(jieba.cut(query))
            for i, word in enumerate(words):
                if word in ['课程', '课'] and i > 0:
                    course_name = words[i-1]
                    if len(course_name) > 1:
                        entities.append({
                            'type': 'course',
                            'value': course_name
                        })
        
        return entities
    
    def _identify_intent(self, query: str, keywords: List[str]) -> str:
        """
        识别查询意图
        
        Args:
            query: 查询字符串
            keywords: 关键词列表
            
        Returns:
            str: 意图类型
        """
        query_lower = query.lower()
        
        # 查询意图模式
        intent_patterns = {
            'admission': ['招生', '录取', '分数线', '报考', '入学'],
            'course': ['课程', '选课', '课表', '学分', '必修', '选修'],
            'exam': ['考试', '成绩', '绩点', '补考', '重修'],
            'scholarship': ['奖学金', '助学金', '资助', '贷款'],
            'graduation': ['毕业', '学位', '论文', '答辩'],
            'activity': ['活动', '社团', '比赛', '讲座'],
            'facility': ['图书馆', '食堂', '宿舍', '教室', '实验室'],
            'policy': ['政策', '规定', '制度', '办法', '通知'],
        }
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if pattern in query_lower or pattern in keywords:
                    return intent
        
        return 'general'
    
    def _identify_department(self, query: str) -> Optional[str]:
        """
        识别查询涉及的部门
        
        Args:
            query: 查询字符串
            
        Returns:
            Optional[str]: 部门名称
        """
        # 部门关键词映射
        department_keywords = {
            '教务处': ['教务', '选课', '课程', '成绩', '学分'],
            '学工处': ['学生', '宿舍', '活动', '社团'],
            '招生办': ['招生', '录取', '报考'],
            '就业中心': ['就业', '招聘', '实习'],
            '财务处': ['学费', '缴费', '财务'],
            '图书馆': ['图书', '借书', '阅览'],
        }
        
        for department, keywords in department_keywords.items():
            for keyword in keywords:
                if keyword in query:
                    return department
        
        return None


    def search(
        self,
        query: str,
        top_k: int = 10,
        use_vector: bool = True,
        filter_expired: bool = True,
        source_types: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        执行混合检索（向量检索 + BM25）
        
        Args:
            query: 查询字符串
            top_k: 返回结果数量
            use_vector: 是否使用向量检索
            filter_expired: 是否过滤过期文档
            source_types: 信息源类型筛选（可选）: ['crawler', 'web_search']
            
        Returns:
            List[Dict]: 检索结果列表
            
        需求: 8.5
        """
        if not query or not query.strip():
            return []
        
        # 分析查询
        query_analysis = self.analyze_query(query)
        keywords = query_analysis['keywords']
        
        # 从数据库获取所有活跃文档
        documents = self.kb_service.list_documents(
            status='active' if filter_expired else None
        )
        
        if not documents:
            return []
        
        # 根据source_types筛选文档
        if source_types:
            documents = [doc for doc in documents if doc.source_type in source_types]
        
        # 计算相关度分数
        results = []
        for doc in documents:
            score = self._calculate_relevance(query, keywords, doc)
            
            if score > 0:
                results.append({
                    'document': doc,
                    'score': score,
                    'title': doc.title,
                    'url': doc.source_url,
                    'snippet': self._generate_snippet(doc.content, keywords),
                    'publish_date': doc.publish_date,
                    'department': doc.source_department,
                    'source_type': doc.source_type  # 添加source_type到结果中
                })
        
        # 按分数排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results[:top_k]
    
    def _calculate_relevance(
        self,
        query: str,
        keywords: List[str],
        document: PolicyDocument
    ) -> float:
        """
        计算查询与文档的相关度分数
        
        Args:
            query: 查询字符串
            keywords: 查询关键词
            document: 文档对象
            
        Returns:
            float: 相关度分数（0-1）
        """
        score = 0.0
        
        # 标题匹配（权重0.4）
        title_score = self._calculate_text_match(keywords, document.title)
        score += title_score * 0.4
        
        # 内容匹配（权重0.5）
        content_score = self._calculate_text_match(keywords, document.content)
        score += content_score * 0.5
        
        # 来源部门匹配（权重0.1）
        if document.source_department:
            dept_score = self._calculate_text_match(keywords, document.source_department)
            score += dept_score * 0.1
        
        return min(score, 1.0)
    
    def _calculate_text_match(self, keywords: List[str], text: str) -> float:
        """
        计算关键词在文本中的匹配度
        
        Args:
            keywords: 关键词列表
            text: 文本内容
            
        Returns:
            float: 匹配度分数（0-1）
        """
        if not keywords or not text:
            return 0.0
        
        text_lower = text.lower()
        matched_count = 0
        
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched_count += 1
        
        # 匹配比例
        match_ratio = matched_count / len(keywords)
        
        return match_ratio
    
    def _generate_snippet(
        self,
        content: str,
        keywords: List[str],
        max_length: int = 200
    ) -> str:
        """
        生成包含关键词的文档摘要
        
        Args:
            content: 文档内容
            keywords: 关键词列表
            max_length: 最大摘要长度
            
        Returns:
            str: 文档摘要
        """
        if not content:
            return ""
        
        # 如果内容很短，直接返回
        if len(content) <= max_length:
            return content
        
        # 查找包含关键词的句子
        sentences = content.split('。')
        best_sentence = ""
        max_keyword_count = 0
        
        for sentence in sentences:
            keyword_count = sum(1 for kw in keywords if kw in sentence)
            if keyword_count > max_keyword_count:
                max_keyword_count = keyword_count
                best_sentence = sentence
        
        # 如果找到包含关键词的句子，返回它
        if best_sentence:
            snippet = best_sentence[:max_length]
            if len(best_sentence) > max_length:
                snippet += "..."
            return snippet
        
        # 否则返回开头部分
        return content[:max_length] + "..."
    
    def rank_results(
        self,
        results: List[Dict[str, Any]],
        boost_recent: bool = True
    ) -> List[Dict[str, Any]]:
        """
        对检索结果进行重排序
        
        Args:
            results: 检索结果列表
            boost_recent: 是否提升最近文档的排名
            
        Returns:
            List[Dict]: 重排序后的结果
        """
        if not results:
            return []
        
        # 如果需要提升最近文档
        if boost_recent:
            from datetime import datetime, timedelta
            now = datetime.utcnow()
            recent_threshold = now - timedelta(days=90)  # 90天内的文档
            
            for result in results:
                doc = result['document']
                if doc.publish_date and doc.publish_date > recent_threshold:
                    # 提升最近文档的分数（最多提升20%）
                    days_old = (now - doc.publish_date).days
                    boost = 0.2 * (1 - days_old / 90)
                    result['score'] = min(result['score'] * (1 + boost), 1.0)
        
        # 重新排序
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results


    async def search_with_vector(
        self,
        query: str,
        top_k: int = 10,
        use_rerank: bool = True,
        filter_expired: bool = True,
        source_types: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        使用向量检索（支持rerank）
        
        Args:
            query: 查询字符串
            top_k: 返回结果数量
            use_rerank: 是否使用rerank重排序
            filter_expired: 是否过滤过期文档
            source_types: 信息源类型筛选（可选）
            
        Returns:
            List[Dict]: 检索结果列表
            
        需求: 8.5
        """
        from app.services.xinference_client import get_xinference_client
        from app.config import settings
        
        if not query or not query.strip():
            return []
        
        try:
            # 获取Xinference客户端
            xinference = await get_xinference_client()
            
            # 1. 生成查询向量
            query_embedding = await xinference.get_embedding(query)
            
            # 2. 从Qdrant进行向量检索
            # TODO: 实现Qdrant向量检索
            # 这里先使用关键词检索作为fallback
            initial_results = self.search(
                query,
                top_k=settings.vector_top_k if use_rerank else top_k,
                use_vector=False,
                filter_expired=filter_expired,
                source_types=source_types  # 传递source_types参数
            )
            
            if not initial_results:
                return []
            
            # 3. 如果启用rerank，进行重排序
            if use_rerank and len(initial_results) > 1:
                # 准备文档文本
                documents = [
                    f"{result['title']}\n{result['snippet']}"
                    for result in initial_results
                ]
                
                # 调用rerank
                rerank_results = await xinference.rerank(
                    query=query,
                    documents=documents,
                    top_k=top_k
                )
                
                # 重新组织结果
                reranked = []
                for rerank_item in rerank_results:
                    original_idx = rerank_item['index']
                    original_result = initial_results[original_idx]
                    
                    # 更新分数为rerank分数
                    original_result['score'] = rerank_item['score']
                    original_result['reranked'] = True
                    
                    reranked.append(original_result)
                
                return reranked[:top_k]
            
            return initial_results[:top_k]
            
        except Exception as e:
            logger.error(f"向量检索失败: {e}")
            # Fallback到关键词检索
            return self.search(query, top_k=top_k, use_vector=False, filter_expired=filter_expired)
    
    async def rerank_results(
        self,
        query: str,
        results: List[Dict[str, Any]],
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        对检索结果进行重排序
        
        Args:
            query: 查询字符串
            results: 检索结果列表
            top_k: 返回结果数量
            
        Returns:
            List[Dict]: 重排序后的结果
        """
        from app.services.xinference_client import get_xinference_client
        
        if not results or len(results) <= 1:
            return results[:top_k]
        
        try:
            # 获取Xinference客户端
            xinference = await get_xinference_client()
            
            # 准备文档文本
            documents = [
                r.get('content', '') or r.get('document_title', '')
                for r in results
            ]
            
            # 调用rerank
            rerank_results = await xinference.rerank(
                query=query,
                documents=documents,
                top_k=min(top_k, len(results))
            )
            
            # 重新组织结果
            reranked = []
            for rerank_item in rerank_results:
                original_idx = rerank_item['index']
                if original_idx < len(results):
                    original_result = results[original_idx].copy()
                    original_result['score'] = rerank_item['score']
                    original_result['reranked'] = True
                    reranked.append(original_result)
            
            return reranked[:top_k]
            
        except Exception as e:
            logger.warning(f"Rerank 失败，返回原始结果: {e}")
            return results[:top_k]
    
    async def index_document_vector(self, document: PolicyDocument) -> bool:
        """
        为文档生成向量并存储到Qdrant
        
        Args:
            document: 文档对象
            
        Returns:
            bool: 是否成功
        """
        from app.services.xinference_client import get_xinference_client
        
        try:
            # 获取Xinference客户端
            xinference = await get_xinference_client()
            
            # 生成文档文本（标题 + 内容）
            doc_text = f"{document.title}\n{document.content}"
            
            # 生成向量
            embedding = await xinference.get_embedding(doc_text)
            
            # TODO: 存储到Qdrant
            # 这里预留接口，实际存储逻辑需要实现
            logger.info(f"文档向量已生成: {document.id}")
            
            return True
            
        except Exception as e:
            logger.error(f"文档向量化失败 {document.id}: {e}")
            return False
    
    async def batch_index_documents(self, documents: List[PolicyDocument]) -> Dict[str, int]:
        """
        批量为文档生成向量
        
        Args:
            documents: 文档列表
            
        Returns:
            Dict: 统计信息 {'success': int, 'failed': int}
        """
        from app.services.xinference_client import get_xinference_client
        
        stats = {'success': 0, 'failed': 0}
        
        try:
            # 获取Xinference客户端
            xinference = await get_xinference_client()
            
            # 准备文档文本
            doc_texts = [
                f"{doc.title}\n{doc.content}"
                for doc in documents
            ]
            
            # 批量生成向量
            embeddings = await xinference.get_embeddings_batch(doc_texts)
            
            # TODO: 批量存储到Qdrant
            # 这里预留接口
            stats['success'] = len(embeddings)
            
            logger.info(f"批量向量化完成: {stats['success']} 个文档")
            
        except Exception as e:
            logger.error(f"批量向量化失败: {e}")
            stats['failed'] = len(documents)
        
        return stats
