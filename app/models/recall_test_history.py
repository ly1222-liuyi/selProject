"""
召回测试历史记录模型
"""

import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import Column, String, Text, DateTime, Float, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class RecallTestHistory(Base):
    """
    召回测试历史记录模型
    """

    __tablename__ = "recall_test_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    knowledge_base_id = Column(String(50), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    retrieval_mode = Column(String(20), nullable=False, default='vector')  # vector, fulltext, hybrid
    top_k = Column(Integer, nullable=False, default=5)
    score_threshold = Column(Float, nullable=False, default=0.0)
    result_count = Column(Integer, nullable=False, default=0)
    elapsed_ms = Column(Float, nullable=False, default=0.0)
    results = Column(JSON, nullable=True)  # 存储召回结果
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    
    def __init__(self, **kwargs):
        if 'created_at' not in kwargs:
            kwargs['created_at'] = get_china_now()
        super().__init__(**kwargs)

    def __repr__(self) -> str:
        return f"<RecallTestHistory(id={self.id}, query='{self.query_text[:30]}...')>"
