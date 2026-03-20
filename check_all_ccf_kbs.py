"""检查所有CCF相关知识库"""
import requests

BASE_URL = "http://localhost:8000"

# 获取所有知识库
resp = requests.get(f'{BASE_URL}/api/knowledge-bases')
kbs = resp.json()

print('所有知识库:')
for kb in kbs:
    print(f'\nID: {kb["id"]}')
    print(f'  名称: {kb["name"]}')
    print(f'  文档数: {kb["documentCount"]}')
    print(f'  向量数: {kb["vectorCount"]}')

# 找到所有CCF相关的知识库
ccf_kbs = [kb for kb in kbs if '计算机' in kb['name'] or 'ccf' in kb['name'].lower()]

print(f'\n\n=== CCF 相关知识库 ({len(ccf_kbs)} 个) ===')

for kb in ccf_kbs:
    kb_id = kb['id']
    print(f'\n{"="*60}')
    print(f'知识库: {kb["name"]}')
    print(f'ID: {kb_id}')
    print(f'向量数: {kb["vectorCount"]}')
    
    # 测试召回
    recall_params = {
        "query": "ccfa",
        "retrieval_mode": "vector",
        "top_k": 5,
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
        if result.get("results"):
            print(f'第一个结果分数: {result["results"][0].get("score", 0)}')
    else:
        print(f'召回失败: {recall_resp.status_code}')
