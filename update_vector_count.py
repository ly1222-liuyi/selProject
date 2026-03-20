"""更新知识库的向量计数"""
import requests
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue

BASE_URL = "http://localhost:8000"

# 获取所有知识库
resp = requests.get(f'{BASE_URL}/api/knowledge-bases')
kbs = resp.json()

print('检查并更新向量计数...\n')

try:
    qdrant = QdrantClient(host="localhost", port=6333)
    
    for kb in kbs:
        kb_id = kb['id']
        db_count = kb['vectorCount']
        
        # 从 Qdrant 获取实际向量数
        try:
            count_result = qdrant.count(
                collection_name="policy_documents",
                count_filter=Filter(
                    must=[
                        FieldCondition(
                            key="knowledge_base_id",
                            match=MatchValue(value=kb_id)
                        )
                    ]
                )
            )
            actual_count = count_result.count
        except Exception as e:
            actual_count = 0
            print(f'  获取 {kb_id} 向量数失败: {e}')
        
        print(f'{kb["name"]}:')
        print(f'  数据库记录: {db_count}')
        print(f'  Qdrant 实际: {actual_count}')
        
        if db_count != actual_count:
            print(f'  -> 需要更新!')
        print()

except Exception as e:
    print(f'Qdrant 连接失败: {e}')
    print('\n尝试通过 API 触发更新...')
    
    # 通过调用向量化 API 来触发更新
    for kb in kbs:
        kb_id = kb['id']
        # 获取知识库详情会触发文档计数更新
        resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}')
        if resp.status_code == 200:
            print(f'{kb["name"]}: 已刷新')
