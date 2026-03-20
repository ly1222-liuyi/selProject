"""
安全扫描报告模型
"""

import uuid
from datetime import datetime, timezone, timedelta
from sqlalchemy import Column, String, DateTime, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base

# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))

def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)

class SecurityReport(Base):
    """
    安全扫描报告模型
    记录每次安全扫描的结果
    """
    
    __tablename__ = "security_reports"
    
    # 主键
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # 扫描信息
    domain = Column(String(255), nullable=False, index=True)
    task_id = Column(String(50), nullable=False, index=True) # 关联的后台任务ID
    status = Column(String(20), nullable=False)  # completed, failed, stopped
    
    # 时间信息
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False, default=get_china_now)
    
    # 统计数据
    pages_scanned = Column(Integer, nullable=False, default=0)
    issues_count = Column(Integer, nullable=False, default=0)
    external_links_count = Column(Integer, nullable=False, default=0)
    
    # 详细结果 (JSON)
    issues = Column(JSON, nullable=False, default=list)
    external_links = Column(JSON, nullable=False, default=list)
    scanned_pages = Column(JSON, nullable=False, default=list)
    issues_summary = Column(JSON, nullable=True) # { "critical": 0, "high": 0 ... }
    
    # 创建时间
    created_at = Column(DateTime, nullable=False, default=get_china_now)
    
    def __repr__(self) -> str:
        return f"<SecurityReport(id={self.id}, domain='{self.domain}', status='{self.status}')>"
