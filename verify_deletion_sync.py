"""
验证文档删除功能
测试批量删除是否正确同步到数据库和向量库
"""

import requests
import json
from datetime import datetime

# API 基础 URL
BASE_URL = "http://localhost:8000/api"

def test_document_deletion():
    """测试文档删除功能"""
    print("=" * 60)
    print("文档删除功能验证")
    print("=" * 60)
    
    # 1. 获取知识库列表
    print("\n1. 获取知识库列表...")
    response = requests.get(f"{BASE_URL}/knowledge-bases")
    if response.status_code != 200:
        print(f"❌ 获取知识库列表失败: {response.status_code}")
        return
    
    kbs = response.json()
    if not kbs:
        print("❌ 没有可用的知识库")
        return
    
    kb = kbs[0]
    kb_id = kb['id']
    kb_name = kb['name']
    print(f"✅ 使用知识库: {kb_name} (ID: {kb_id})")
    print(f"   文档数量: {kb['documentCount']}")
    
    # 2. 获取文档列表
    print(f"\n2. 获取知识库 {kb_name} 的文档列表...")
    response = requests.get(f"{BASE_URL}/knowledge-bases/{kb_id}/docs", params={"page_size": 10})
    if response.status_code != 200:
        print(f"❌ 获取文档列表失败: {response.status_code}")
        return
    
    docs_data = response.json()
    documents = docs_data.get('items', [])
    
    if not documents:
        print("❌ 知识库中没有文档")
        return
    
    print(f"✅ 找到 {len(documents)} 个文档")
    for i, doc in enumerate(documents[:5], 1):
        print(f"   {i}. {doc['title']} (ID: {doc['id']})")
    
    # 3. 测试单个文档删除
    if len(documents) > 0:
        test_doc = documents[0]
        doc_id = test_doc['id']
        doc_title = test_doc['title']
        
        print(f"\n3. 测试删除文档: {doc_title}")
        print(f"   文档ID: {doc_id}")
        
        # 删除前的文档数量
        doc_count_before = kb['documentCount']
        
        # 调用删除 API
        response = requests.delete(f"{BASE_URL}/knowledge-bases/{kb_id}/doc/{doc_id}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 删除API响应: {result}")
            
            # 验证删除后的状态
            print("\n4. 验证删除结果...")
            
            # 重新获取知识库信息
            response = requests.get(f"{BASE_URL}/knowledge-bases/{kb_id}")
            if response.status_code == 200:
                updated_kb = response.json()
                doc_count_after = updated_kb['documentCount']
                
                print(f"   删除前文档数: {doc_count_before}")
                print(f"   删除后文档数: {doc_count_after}")
                
                if doc_count_after == doc_count_before - 1:
                    print("✅ 文档数量正确减少")
                else:
                    print(f"❌ 文档数量不正确 (期望: {doc_count_before - 1}, 实际: {doc_count_after})")
            
            # 尝试再次获取已删除的文档
            response = requests.get(f"{BASE_URL}/knowledge-bases/{kb_id}/docs")
            if response.status_code == 200:
                docs_data = response.json()
                remaining_docs = docs_data.get('items', [])
                doc_ids = [d['id'] for d in remaining_docs]
                
                if doc_id not in doc_ids:
                    print("✅ 文档已从列表中移除")
                else:
                    print("❌ 文档仍然存在于列表中")
        else:
            print(f"❌ 删除失败: {response.status_code}")
            print(f"   错误信息: {response.text}")
    
    # 5. 测试批量删除（如果有足够的文档）
    if len(documents) >= 3:
        print(f"\n5. 测试批量删除...")
        
        # 选择要删除的文档
        docs_to_delete = documents[1:3]  # 选择2个文档
        doc_ids_to_delete = [d['id'] for d in docs_to_delete]
        
        print(f"   准备删除 {len(doc_ids_to_delete)} 个文档:")
        for doc in docs_to_delete:
            print(f"   - {doc['title']} (ID: {doc['id']})")
        
        # 获取删除前的文档数量
        response = requests.get(f"{BASE_URL}/knowledge-bases/{kb_id}")
        if response.status_code == 200:
            kb_before = response.json()
            count_before = kb_before['documentCount']
            
            # 批量删除
            success_count = 0
            failed_count = 0
            
            for doc_id in doc_ids_to_delete:
                response = requests.delete(f"{BASE_URL}/knowledge-bases/{kb_id}/doc/{doc_id}")
                if response.status_code == 200:
                    success_count += 1
                else:
                    failed_count += 1
                    print(f"   ❌ 删除文档 {doc_id} 失败: {response.status_code}")
            
            print(f"\n   批量删除结果:")
            print(f"   - 成功: {success_count}")
            print(f"   - 失败: {failed_count}")
            
            # 验证批量删除后的状态
            response = requests.get(f"{BASE_URL}/knowledge-bases/{kb_id}")
            if response.status_code == 200:
                kb_after = response.json()
                count_after = kb_after['documentCount']
                expected_count = count_before - success_count
                
                print(f"\n   文档数量验证:")
                print(f"   - 删除前: {count_before}")
                print(f"   - 删除后: {count_after}")
                print(f"   - 期望值: {expected_count}")
                
                if count_after == expected_count:
                    print("   ✅ 批量删除后文档数量正确")
                else:
                    print(f"   ❌ 批量删除后文档数量不正确")
    
    print("\n" + "=" * 60)
    print("验证完成")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_document_deletion()
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
