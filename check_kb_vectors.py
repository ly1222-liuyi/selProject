"""检查知识库向量化状态"""
import requests

BASE_URL = "http://localhost:8000"

# 获取知识库列表
resp = requests.get(f'{BASE_URL}/api/knowledge-bases')
kbs = resp.json()
print('知识库列表:')
for kb in kbs:
    print(f'  - {kb["name"]} (ID: {kb["id"]}, 文档数: {kb["documentCount"]}, 向量数: {kb["vectorCount"]})')

# 找到中国计算机学会的知识库
target_kb = None
for kb in kbs:
    if '计算机' in kb['name'] or 'ccf' in kb['name'].lower():
        target_kb = kb
        break

if target_kb:
    kb_id = target_kb['id']
    print(f'\n目标知识库: {target_kb["name"]}')
    print(f'向量数量: {target_kb["vectorCount"]}')
    
    # 获取文档列表
    docs_resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}/documents')
    if docs_resp.status_code == 200:
        docs = docs_resp.json()
        doc_list = docs.get('documents', [])
        print(f'文档数量: {len(doc_list)}')
        
        for doc in doc_list[:3]:
            print(f'\n  文档: {doc.get("title", "无标题")}')
            print(f'  ID: {doc.get("id", "")}')
            content = doc.get('content', '')
            if content:
                print(f'  内容长度: {len(content)} 字符')
                print(f'  内容预览: {content[:200]}...')
            else:
                print('  内容: 空')
    
    # 测试召回
    print('\n\n=== 测试召回 ===')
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
        print(f'耗时: {result.get("elapsed_ms", 0)}ms')
        
        for r in result.get('results', []):
            print(f'\n  - 文档: {r.get("document_title", "未知")}')
            print(f'    分数: {r.get("score", 0)}')
            print(f'    内容: {r.get("content", "")[:100]}...')
    else:
        print(f'召回失败: {recall_resp.status_code}')
        print(recall_resp.text)
else:
    print('未找到目标知识库')
