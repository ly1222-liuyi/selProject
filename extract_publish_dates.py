"""
从已爬取文档的内容中提取发布时间并更新数据库
"""

import re
import sys
import os
from datetime import datetime
from typing import Optional

# 添加项目路径
sys.path.insert(0, '.')

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.policy_document import PolicyDocument


def get_database_url():
    """获取数据库连接URL"""
    return os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/campus_kb")


def extract_publish_date_from_content(content: str) -> Optional[datetime]:
    """
    从文档内容中提取发布时间
    
    Args:
        content: 文档内容
        
    Returns:
        Optional[datetime]: 提取到的发布时间
    """
    if not content:
        return None
    
    # 常见的日期模式（按优先级排序，优先匹配带时间的）
    date_patterns = [
        # 发布时间：2024-01-15 17:15:30 或 2024-01-15 17:15（优先匹配带时间的）
        (r'发布(?:时间|日期)[：:\s]*(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 发布时间：2024年1月15日 17:15
        (r'发布(?:时间|日期)[：:\s]*(\d{4})年(\d{1,2})月(\d{1,2})日?\s*(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 时间：2024-01-15 17:15
        (r'(?:发布|更新|创建)?时间[：:\s]*(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 日期：2024-01-15 17:15
        (r'日期[：:\s]*(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 2024-01-15 17:15:30（独立出现）
        (r'(?:^|[\s\n])(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 2024年01月15日 17:15
        (r'(\d{4})年(\d{1,2})月(\d{1,2})日\s*(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?', 'ymd_hms'),
        # 发布时间/日期：2024-01-15 或 2024/01/15（不带时间）
        (r'发布(?:时间|日期)[：:\s]*(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?', 'ymd'),
        # 时间：2024-01-15（不带时间）
        (r'(?:发布|更新|创建)?时间[：:\s]*(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?', 'ymd'),
        # 日期：2024-01-15（不带时间）
        (r'日期[：:\s]*(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})日?', 'ymd'),
        # 2024年01月15日（不带时间）
        (r'(\d{4})年(\d{1,2})月(\d{1,2})日', 'ymd'),
        # 2024-01-15 或 2024/01/15（独立出现，不带时间）
        (r'(?:^|[\s\n])(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?:[\s\n]|$)', 'ymd'),
        # 01-15-2024 或 01/15/2024（美式日期）
        (r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', 'mdy'),
    ]
    
    for pattern, date_format in date_patterns:
        match = re.search(pattern, content)
        if match:
            try:
                if date_format == 'ymd_hms':
                    year = int(match.group(1))
                    month = int(match.group(2))
                    day = int(match.group(3))
                    hour = int(match.group(4))
                    minute = int(match.group(5))
                    second = int(match.group(6)) if match.group(6) else 0
                    # 验证日期时间有效性
                    if 1990 <= year <= 2030 and 1 <= month <= 12 and 1 <= day <= 31 and 0 <= hour <= 23 and 0 <= minute <= 59:
                        return datetime(year, month, day, hour, minute, second)
                elif date_format == 'ymd':
                    year = int(match.group(1))
                    month = int(match.group(2))
                    day = int(match.group(3))
                    # 验证日期有效性
                    if 1990 <= year <= 2030 and 1 <= month <= 12 and 1 <= day <= 31:
                        return datetime(year, month, day)
                elif date_format == 'mdy':
                    month = int(match.group(1))
                    day = int(match.group(2))
                    year = int(match.group(3))
                    # 验证日期有效性
                    if 1990 <= year <= 2030 and 1 <= month <= 12 and 1 <= day <= 31:
                        return datetime(year, month, day)
            except (ValueError, IndexError):
                continue
    
    return None


def update_publish_dates():
    """更新所有文档的发布时间"""
    # 创建数据库连接
    database_url = get_database_url()
    print(f"连接数据库: {database_url}")
    
    engine = create_engine(database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 获取所有文档（重新提取以更新时间部分）
        docs = db.query(PolicyDocument).all()
        
        print(f"找到 {len(docs)} 个文档，开始重新提取发布时间...")
        
        updated_count = 0
        failed_count = 0
        skipped_count = 0
        
        for doc in docs:
            publish_date = extract_publish_date_from_content(doc.content)
            
            if publish_date:
                # 检查是否需要更新（日期或时间不同）
                if doc.publish_date != publish_date:
                    old_date = doc.publish_date.strftime('%Y-%m-%d %H:%M:%S') if doc.publish_date else 'None'
                    doc.publish_date = publish_date
                    updated_count += 1
                    print(f"✓ 更新文档 [{doc.title[:30]}...]: {old_date} -> {publish_date.strftime('%Y-%m-%d %H:%M:%S')}")
                else:
                    skipped_count += 1
            else:
                if not doc.publish_date:
                    failed_count += 1
                    # 显示内容前200字符，帮助调试
                    preview = doc.content[:200].replace('\n', ' ') if doc.content else ''
                    print(f"✗ 未找到日期 [{doc.title[:30]}...]: {preview}...")
                else:
                    skipped_count += 1
        
        # 提交更改
        db.commit()
        
        print(f"\n完成！更新了 {updated_count} 个文档，{failed_count} 个文档未找到发布时间，{skipped_count} 个文档无需更新")
        
    except Exception as e:
        print(f"错误: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    update_publish_dates()
