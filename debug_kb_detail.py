"""详细调试知识库召回问题"""
import requests

BASE_URL = "http://localhost:8000"

# 获取所有知识库
resp = requests.get(f'{BASE_URL}/api/knowledge-bases')
kbs = resp.json()

print('所有知识库:')
for kb in kbs:
    print(f'  {kb["id"]}: {kb["name"]} (文档:{kb["documentCount"]}, 向量:{kb["vectorCount"]})')

# 找到 CCF 知识库
ccf_kbs = [kb for kb in kbs if '计算机' in kb['name']]
print(f'\n找到 {len(ccf_kbs)} 个 CCF 知识库')

for kb in ccf_kbs:
    kb_id = kb['id']
    print(f'\n{"="*60}')
    print(f'测试知识库: {kb["name"]}')
    print(f'ID: {kb_id}')
    print(f'向量数: {kb["vectorCount"]}')
    
    # 获取文档列表
    docs_resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}/documents')
    if docs_resp.status_code == 200:
        docs_data = docs_resp.json()
        doc_list = docs_data.get('documents', [])
        print(f'文档数: {len(doc_list)}')
        
        if doc_list:
            doc = doc_list[0]
            print(f'第一个文档:')
            print(f'  ID: {doc.get("id")}')
            print(f'  标题: {doc.get("title")}')
            print(f'  knowledge_base_id: {doc.get("knowledge_base_id")}')
    
    # 测试向量检索
    print(f'\n--- 向量检索测试 ---')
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
        print(f'向量检索结果数: {result.get("total", 0)}')
        if result.get("results"):
            print(f'第一个结果分数: {result["results"][0].get("score")}')
    else:
        print(f'向量检索失败: {recall_resp.status_code}')
        print(recall_resp.text[:500])
    
    # 测试全文检索
    print(f'\n--- 全文检索测试 ---')
    recall_params["retrieval_mode"] = "fulltext"
    
    recall_resp = requests.post(
        f'{BASE_URL}/api/knowledge-bases/{kb_id}/recall-test',
        json=recall_params
    )
    
    if recall_resp.status_code == 200:
        result = recall_resp.json()
        print(f'全文检索结果数: {result.get("total", 0)}')
        if result.get("results"):
            print(f'第一个结果分数: {result["results"][0].get("score")}')
    else:
        print(f'全文检索失败: {recall_resp.status_code}')
