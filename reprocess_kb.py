"""重新处理知识库的 RAG"""
import requests

BASE_URL = "http://localhost:8000"

# 对知识库执行 RAG 重新处理
kb_id = '1767577074512'
print(f'对知识库 {kb_id} 执行 RAG 重新处理...')

resp = requests.post(
    f'{BASE_URL}/api/knowledge-bases/{kb_id}/rag-process',
    params={'force': True}
)

if resp.status_code == 200:
    result = resp.json()
    print('处理结果:')
    print(f'  成功: {result.get("success")}')
    print(f'  总文档数: {result.get("total")}')
    print(f'  已处理: {result.get("processed")}')
    print(f'  分段总数: {result.get("chunks_total")}')
    print(f'  向量化数: {result.get("vectorized_total")}')
    print(f'  消息: {result.get("message")}')
else:
    print(f'处理失败: {resp.status_code}')
    print(resp.text)

# 重新测试召回
print('\n\n=== 重新测试召回 ===')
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

if recall_resp.status_code == 200:
    result = recall_resp.json()
    print(f'召回结果数量: {result.get("total", 0)}')
    
    for i, r in enumerate(result.get('results', [])):
        print(f'\n结果 {i+1}:')
        print(f'  分数: {r.get("score", 0)}')
        print(f'  文档: {r.get("document_title", "未知")}')
        print(f'  内容: {r.get("content", "")[:150]}...')
