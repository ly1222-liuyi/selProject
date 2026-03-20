"""清空所有文档（包括上传的文件）"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
from app.database import get_db
from app.models.policy_document import PolicyDocument
from app.services.knowledge_base import KnowledgeBaseService

async def clear_all_documents():
    """清空所有文档"""
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 获取所有文档
        all_docs = db.query(PolicyDocument).all()
        print(f"找到 {len(all_docs)} 个文档")
        
        if not all_docs:
            print("没有文档需要删除")
            return
        
        # 询问确认
        response = input(f"\n确定要删除所有 {len(all_docs)} 个文档吗？(yes/no): ")
        
        if response.lower() != 'yes':
            print("取消删除")
            return
        
        # 删除所有文档
        print("\n开始删除...")
        deleted_count = 0
        failed_count = 0
        
        for i, doc in enumerate(all_docs, 1):
            try:
                kb_service.delete_document(doc.id)
                deleted_count += 1
                if i % 10 == 0:
                    print(f"  已删除 {i}/{len(all_docs)} 个文档...")
            except Exception as e:
                failed_count += 1
                print(f"  删除失败: {doc.id}, {e}")
        
        print(f"\n删除完成:")
        print(f"  成功: {deleted_count}")
        print(f"  失败: {failed_count}")
        
        # 验证
        remaining = db.query(PolicyDocument).count()
        print(f"\n剩余文档数: {remaining}")
        
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(clear_all_documents())
