"""
清理孤立的向量
删除 Qdrant 中没有对应文档的向量
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import get_db
from app.models.policy_document import PolicyDocument
from app.services.vectorization import get_vectorization_service
from app.qdrant_client import get_qdrant_client
from app.config import settings

async def clean_orphan_vectors():
    """清理孤立的向量"""
    print("=" * 80)
    print("清理孤立向量")
    print("=" * 80)
    
    # 获取数据库会话
    db = next(get_db())
    
    try:
        # 1. 获取所有文档ID
        print("\n1. 获取数据库中的所有文档ID...")
        docs = db.query(PolicyDocument).all()
        doc_ids = {str(doc.id) for doc in docs}
        print(f"   找到 {len(doc_ids)} 个文档")
        
        # 2. 获取 Qdrant 中的所有向量
        print("\n2. 获取 Qdrant 中的所有向量...")
        qdrant_client = get_qdrant_client()
        
        # 滚动获取所有点
        offset = None
        all_points = []
        batch_size = 100
        
        while True:
            try:
                response = qdrant_client.scroll(
                    collection_name=settings.qdrant_collection_name,
                    limit=batch_size,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False
                )
                
                points = response.get('result', {}).get('points', [])
                if not points:
                    break
                
                all_points.extend(points)
                
                # 获取下一个offset
                next_offset = response.get('result', {}).get('next_page_offset')
                if next_offset is None:
                    break
                offset = next_offset
                
                print(f"   已获取 {len(all_points)} 个向量...")
            except Exception as e:
                print(f"   ⚠️  获取向量时出错: {e}")
                break
        
        print(f"   Qdrant 中共有 {len(all_points)} 个向量")
        
        # 3. 找出孤立的向量
        print("\n3. 查找孤立的向量...")
        orphan_points = []
        orphan_doc_ids = set()
        
        for point in all_points:
            payload = point.get('payload', {})
            doc_id = payload.get('doc_id')
            
            if doc_id and doc_id not in doc_ids:
                orphan_points.append(point)
                orphan_doc_ids.add(doc_id)
        
        print(f"   找到 {len(orphan_points)} 个孤立向量")
        print(f"   涉及 {len(orphan_doc_ids)} 个已删除的文档")
        
        if orphan_doc_ids:
            print(f"\n   孤立文档ID列表（前10个）:")
            for i, doc_id in enumerate(list(orphan_doc_ids)[:10], 1):
                # 统计该文档的向量数量
                count = sum(1 for p in orphan_points if p.get('payload', {}).get('doc_id') == doc_id)
                print(f"   {i}. {doc_id} ({count} 个向量)")
        
        # 4. 询问是否删除
        if orphan_points:
            print(f"\n⚠️  发现 {len(orphan_points)} 个孤立向量需要清理")
            response = input("\n是否删除这些孤立向量? (yes/no): ")
            
            if response.lower() == 'yes':
                print("\n4. 删除孤立向量...")
                
                # 获取向量化服务
                vectorization_service = await get_vectorization_service()
                
                # 按文档ID删除
                deleted_count = 0
                failed_count = 0
                
                for doc_id in orphan_doc_ids:
                    try:
                        success = vectorization_service.delete_document_vectors(doc_id)
                        if success:
                            # 统计删除的向量数量
                            count = sum(1 for p in orphan_points if p.get('payload', {}).get('doc_id') == doc_id)
                            deleted_count += count
                            print(f"   ✅ 删除文档 {doc_id} 的 {count} 个向量")
                        else:
                            failed_count += 1
                            print(f"   ❌ 删除文档 {doc_id} 的向量失败")
                    except Exception as e:
                        failed_count += 1
                        print(f"   ❌ 删除文档 {doc_id} 的向量时出错: {e}")
                
                print(f"\n清理结果:")
                print(f"   成功删除: {deleted_count} 个向量")
                print(f"   失败: {failed_count} 个文档")
                
                # 5. 验证清理结果
                print("\n5. 验证清理结果...")
                
                # 重新获取向量数量
                response = qdrant_client.scroll(
                    collection_name=settings.qdrant_collection_name,
                    limit=1,
                    with_payload=False,
                    with_vectors=False
                )
                
                # 获取集合信息
                try:
                    collection_info = qdrant_client.get_collection(settings.qdrant_collection_name)
                    points_count = collection_info.get('result', {}).get('points_count', 0)
                    print(f"   清理后向量数量: {points_count}")
                    print(f"   数据库文档数量: {len(doc_ids)}")
                    
                    if points_count > len(doc_ids):
                        print(f"   ⚠️  仍有 {points_count - len(doc_ids)} 个多余的向量")
                    elif points_count == len(doc_ids):
                        print(f"   ✅ 向量数量与文档数量一致")
                    else:
                        print(f"   ⚠️  向量数量少于文档数量，可能有文档未向量化")
                except Exception as e:
                    print(f"   ⚠️  获取集合信息失败: {e}")
            else:
                print("\n取消删除操作")
        else:
            print(f"\n✅ 没有发现孤立向量，数据一致")
        
        print("\n" + "=" * 80)
        print("清理完成")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 清理过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(clean_orphan_vectors())
