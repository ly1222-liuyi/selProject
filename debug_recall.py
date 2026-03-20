"""调试召回问题"""
import requests
from qdrant_client import QdrantClient

BASE_URL = "http://localhost:8000"

# 你测试的知识库ID（从截图看是第一个CCF知识库）
kb_id = '1767577074512'

print(f'=== 调试知识库 {kb_id} ===\n')

# 1. 检查知识库信息
kb_resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}')
if kb_resp.status_code == 200:
    kb = kb_resp.json()
    print(f'知识库名称: {kb["name"]}')
    print(f'文档数: {kb["documentCount"]}')
    print(f'向量数: {kb["vectorCount"]}')
else:
    print(f'获取知识库失败: {kb_resp.status_code}')

# 2. 直接查询 Qdrant 看看有多少向量
print('\n=== 检查 Qdrant 向量数据 ===')
try:
    qdrant = QdrantClient(host="localhost", port=6333)
    
    # 获取集合信息
    collection_info = qdrant.get_collection("policy_documents")
    print(f'Qdrant 集合总向量数: {collection_info.points_count}')
    
    # 搜索该知识库的向量
    from qdrant_client.models import Filter, FieldCondition, MatchValue
    
    # 先滚动获取该知识库的所有向量
    results = qdrant.scroll(
        collection_name="policy_documents",
        scroll_filter=Filter(
            must=[
                FieldCondition(
                    key="knowledge_base_id",
                    match=MatchValue(value=kb_id)
                )
            ]
        ),
        limit=100,
        with_payload=True,
        with_vectors=False
    )
    
    points = results[0]
    print(f'\n该知识库在 Qdrant 中的向量数: {len(points)}')
    
    if points:
        print('\n前3个向量的 payload:')
        for i, point in enumerate(points[:3]):
            print(f'\n  向量 {i+1} (ID: {point.id}):')
            payload = point.payload
            print(f'    doc_id: {payload.get("doc_id", "无")}')
            print(f'    title: {payload.get("title", "无")}')
            print(f'    knowledge_base_id: {payload.get("knowledge_base_id", "无")}')
            text = payload.get("text", "")
            print(f'    text 长度: {len(text)}')
            print(f'    text 预览: {text[:100]}...' if text else '    text: 空')
    else:
        print('\n该知识库在 Qdrant 中没有向量数据！')
        
        # 检查是否有其他知识库ID的数据
        print('\n检查所有知识库ID...')
        all_results = qdrant.scroll(
            collection_name="policy_documents",
            limit=10,
            with_payload=True,
            with_vectors=False
        )
        
        kb_ids_found = set()
        for point in all_results[0]:
            kb_id_in_payload = point.payload.get("knowledge_base_id", "未知")
            kb_ids_found.add(kb_id_in_payload)
        
        print(f'Qdrant 中存在的知识库ID: {kb_ids_found}')

except Exception as e:
    print(f'Qdrant 查询失败: {e}')

# 3. 测试召回 API
print('\n\n=== 测试召回 API ===')
recall_params = {
    "query": "ccfa",
    "retrieval_mode": "vector",
    "top_k": 10,
    "enable_rerank": False,
    "enable_score_threshold": False,
    "score_threshold": 0.0
}

recall_resp = requests.post(
    f'{BASE_URL}/api/knowledge-bases/{kb_id}/recall-test',
    json=recall_params
)

print(f'API 状态码: {recall_resp.status_code}')
if recall_resp.status_code == 200:
    result = recall_resp.json()
    print(f'召回结果数量: {result.get("total", 0)}')
    print(f'耗时: {result.get("elapsed_ms", 0)}ms')
    
    if result.get("results"):
        for i, r in enumerate(result["results"][:3]):
            print(f'\n结果 {i+1}:')
            print(f'  分数: {r.get("score")}')
            print(f'  文档ID: {r.get("document_id")}')
            print(f'  文档标题: {r.get("document_title")}')
    else:
        print('没有召回结果')
else:
    print(f'召回失败: {recall_resp.text}')
