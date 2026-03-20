"""检查知识库类型"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db
from app.models.policy_document import PolicyDocument
from collections import Counter

db = next(get_db())

try:
    # 查询所有文档
    all_docs = db.query(PolicyDocument).all()
    
    # 统计知识库类型
    kb_types = Counter([d.knowledge_base_id for d in all_docs])
    
    print(f"知识库类型分布:")
    for kb_id, count in kb_types.most_common():
        print(f"  {kb_id}: {count} 个文档")
    
    # 查看非默认/智能知识库的文档
    other_docs = [d for d in all_docs if d.knowledge_base_id not in ['default', 'smart_default']]
    
    if other_docs:
        print(f"\n其他知识库的文档示例:")
        for i, doc in enumerate(other_docs[:5], 1):
            title = doc.title[:50] + '...' if len(doc.title) > 50 else doc.title
            print(f"  {i}. {title}")
            print(f"     知识库ID: {doc.knowledge_base_id}")
            print(f"     URL: {doc.source_url}")
            print(f"     内容长度: {len(doc.content)}")
            print()
    
finally:
    db.close()
