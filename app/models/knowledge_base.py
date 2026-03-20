"""
知识库数据模型
"""

import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean, Float, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class KnowledgeBase(Base):
    """
    知识库模型
    用于管理不同的知识库集合
    """

    __tablename__ = "knowledge_bases"

    id = Column(String(50), primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    color = Column(String(20), nullable=False, default='#4285f4')
    document_count = Column(Integer, nullable=False, default=0)
    vector_count = Column(Integer, nullable=False, default=0)
    
    # 分段设置
    segment_mode = Column(String(20), nullable=False, default='general')  # general, parent-child
    segment_identifier = Column(String(20), nullable=False, default='\\n\\n')
    max_segment_length = Column(Integer, nullable=False, default=500)
    overlap_length = Column(Integer, nullable=False, default=50)
    
    # 父子分段设置
    parent_chunk_type = Column(String(20), nullable=True, default='paragraph')  # paragraph, fulltext
    parent_segment_identifier = Column(String(20), nullable=True, default='\\n\\n')
    parent_max_length = Column(Integer, nullable=True, default=500)
    child_segment_identifier = Column(String(20), nullable=True, default='\\n')
    child_max_length = Column(Integer, nullable=True, default=200)
    
    # 文本预处理
    remove_extra_spaces = Column(Boolean, nullable=False, default=True)
    remove_urls = Column(Boolean, nullable=False, default=True)
    use_qa_segment = Column(Boolean, nullable=False, default=False)
    qa_language = Column(String(20), nullable=True, default='Chinese')
    
    # 索引方式
    index_mode = Column(String(20), nullable=False, default='quality')  # quality, economy
    
    # Embedding模型
    embedding_model = Column(String(100), nullable=True)
    
    # 检索设置
    retrieval_mode = Column(String(20), nullable=False, default='vector')  # vector, fulltext, hybrid
    enable_rerank = Column(Boolean, nullable=False, default=True)
    rerank_model = Column(String(100), nullable=True)
    top_k = Column(Integer, nullable=False, default=3)
    enable_score_threshold = Column(Boolean, nullable=False, default=False)
    score_threshold = Column(Float, nullable=False, default=0.5)
    
    # 混合检索设置
    hybrid_mode = Column(String(20), nullable=True, default='rerank')
    semantic_weight = Column(Float, nullable=True, default=0.7)
    
    # 排序顺序
    sort_order = Column(Integer, nullable=False, default=0)
    
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    updated_at = Column(DateTime, nullable=False, default=get_china_now, onupdate=get_china_now)

    def __repr__(self) -> str:
        return f"<KnowledgeBase(id={self.id}, name='{self.name}')>"
