"""检查最近的文档"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db
from app.models.policy_document import PolicyDocument

db = next(get_db())

try:
    # 查询所有文档
    all_docs = db.query(PolicyDocument).all()
    print(f"总文档数: {len(all_docs)}")
    
    # 按知识库分组
    default_docs = [d for d in all_docs if d.knowledge_base_id == 'default']
    smart_docs = [d for d in all_docs if d.knowledge_base_id == 'smart_default']
    other_docs = [d for d in all_docs if d.knowledge_base_id not in ['default', 'smart_default']]
    
    print(f"\n知识库分布:")
    print(f"  默认知识库: {len(default_docs)}")
    print(f"  智能知识库: {len(smart_docs)}")
    print(f"  其他知识库: {len(other_docs)}")
    
    # 查看最近的文档
    recent_docs = db.query(PolicyDocument).filter(
        PolicyDocument.knowledge_base_id == 'default'
    ).order_by(PolicyDocument.crawl_date.desc()).limit(10).all()
    
    print(f"\n最近的10个文档:")
    for i, doc in enumerate(recent_docs, 1):
        title = doc.title[:50] + '...' if len(doc.title) > 50 else doc.title
        print(f"  {i}. {title}")
        print(f"     URL: {doc.source_url}")
        print(f"     爬取时间: {doc.crawl_date}")
        print(f"     内容长度: {len(doc.content)}")
        print()
    
finally:
    db.close()
