"""
修复知识库文档数量不一致的问题
检查默认知识库和智能默认知识库的文档配对情况
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import get_db
from app.models.knowledge_base import KnowledgeBase
from app.models.policy_document import PolicyDocument

def fix_document_counts():
    """修复知识库文档数量"""
    print("=" * 80)
    print("修复知识库文档数量")
    print("=" * 80)
    
    # 获取数据库会话
    db = next(get_db())
    
    try:
        # 1. 获取所有知识库
        print("\n1. 获取知识库列表...")
        kbs = db.query(KnowledgeBase).all()
        
        for kb in kbs:
            # 统计实际文档数量
            actual_count = db.query(PolicyDocument).filter(
                PolicyDocument.knowledge_base_id == kb.id
            ).count()
            
            print(f"\n知识库: {kb.name} (ID: {kb.id})")
            print(f"  记录的文档数: {kb.document_count}")
            print(f"  实际文档数: {actual_count}")
            
            if kb.document_count != actual_count:
                print(f"  ⚠️  数量不一致，正在修复...")
                kb.document_count = actual_count
                print(f"  ✅ 已更新为: {actual_count}")
        
        # 2. 检查默认知识库和智能知识库的配对情况
        print("\n\n2. 检查文档配对情况...")
        
        default_docs = db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == 'default'
        ).all()
        
        smart_docs = db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == 'smart_default'
        ).all()
        
        print(f"\n默认知识库文档数: {len(default_docs)}")
        print(f"智能知识库文档数: {len(smart_docs)}")
        
        # 创建 source_url 映射
        default_urls = {doc.source_url: doc for doc in default_docs}
        smart_urls = {doc.source_url: doc for doc in smart_docs}
        
        # 检查配对情况
        unpaired_default = []
        unpaired_smart = []
        
        print("\n检查默认知识库文档的配对...")
        for doc in default_docs:
            smart_url = f"{doc.source_url}#smart"
            if smart_url not in smart_urls:
                unpaired_default.append(doc)
                print(f"  ⚠️  未配对: {doc.title}")
                print(f"     URL: {doc.source_url}")
        
        print(f"\n检查智能知识库文档的配对...")
        for doc in smart_docs:
            if doc.source_url.endswith('#smart'):
                original_url = doc.source_url[:-6]
                if original_url not in default_urls:
                    unpaired_smart.append(doc)
                    print(f"  ⚠️  未配对: {doc.title}")
                    print(f"     URL: {doc.source_url}")
        
        print(f"\n\n配对统计:")
        print(f"  默认知识库未配对文档: {len(unpaired_default)}")
        print(f"  智能知识库未配对文档: {len(unpaired_smart)}")
        
        if unpaired_default or unpaired_smart:
            print(f"\n⚠️  发现 {len(unpaired_default) + len(unpaired_smart)} 个未配对的文档")
            print(f"   这些文档可能需要手动处理或删除")
            
            # 询问是否删除未配对的文档
            response = input("\n是否删除未配对的文档? (yes/no): ")
            if response.lower() == 'yes':
                print("\n删除未配对的文档...")
                
                for doc in unpaired_default:
                    print(f"  删除默认知识库文档: {doc.title}")
                    db.delete(doc)
                
                for doc in unpaired_smart:
                    print(f"  删除智能知识库文档: {doc.title}")
                    db.delete(doc)
                
                # 重新统计文档数量
                for kb in kbs:
                    kb.document_count = db.query(PolicyDocument).filter(
                        PolicyDocument.knowledge_base_id == kb.id
                    ).count()
                
                print(f"\n✅ 已删除 {len(unpaired_default) + len(unpaired_smart)} 个未配对的文档")
        else:
            print(f"\n✅ 所有文档都已正确配对")
        
        # 提交更改
        db.commit()
        
        # 3. 显示最终结果
        print("\n\n3. 最终结果:")
        kbs = db.query(KnowledgeBase).all()
        for kb in kbs:
            print(f"\n{kb.name} (ID: {kb.id})")
            print(f"  文档数量: {kb.document_count}")
            print(f"  向量数量: {kb.vector_count}")
        
        print("\n" + "=" * 80)
        print("修复完成")
        print("=" * 80)
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ 修复过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    fix_document_counts()
