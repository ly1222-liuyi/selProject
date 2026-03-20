"""检查 cxcy.hbu.edu.cn 相关文档"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings

engine = create_engine(settings.database_url)

with engine.connect() as conn:
    # 统计 cxcy 相关文档
    result = conn.execute(text("""
        SELECT knowledge_base_id, COUNT(*) as count
        FROM policy_documents 
        WHERE source_url LIKE '%cxcy.hbu.edu.cn%'
        GROUP BY knowledge_base_id
    """))
    
    print("cxcy.hbu.edu.cn 文档统计:")
    for row in result:
        print(f"  {row[0]}: {row[1]} 个文档")
    
    # 检查最新爬取的文档是否有外链
    result = conn.execute(text("""
        SELECT title, source_url, 
               CASE WHEN external_links IS NOT NULL THEN json_array_length(external_links::json) ELSE 0 END as link_count
        FROM policy_documents 
        WHERE source_url LIKE '%cxcy.hbu.edu.cn%'
        AND knowledge_base_id = 'default'
        ORDER BY crawl_date DESC
        LIMIT 5
    """))
    
    print("\n最新爬取的文档（默认知识库）:")
    for row in result:
        print(f"  {row[0][:40]}... - 外链数: {row[2]}")
