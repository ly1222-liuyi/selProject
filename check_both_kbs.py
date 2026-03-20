"""检查两个CCF知识库的区别"""
import requests

BASE_URL = "http://localhost:8000"

# 两个知识库ID
kb_ids = ['1767577074512', '1767579661847']

for kb_id in kb_ids:
    print(f'\n{"="*60}')
    print(f'知识库 ID: {kb_id}')
    print('='*60)
    
    # 获取知识库详情
    kb_resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}')
    if kb_resp.status_code == 200:
        kb = kb_resp.json()
        print(f'名称: {kb["name"]}')
        print(f'文档数: {kb["documentCount"]}')
        print(f'向量数: {kb["vectorCount"]}')
    
    # 获取文档列表
    docs_resp = requests.get(f'{BASE_URL}/api/knowledge-bases/{kb_id}/documents')
    if docs_resp.status_code == 200:
        docs = docs_resp.json()
        doc_list = docs.get('documents', [])
        print(f'\n文档列表 ({len(doc_list)} 个):')
        
        for doc in doc_list:
            print(f'\n  文档: {doc.get("title", "无标题")}')
            print(f'  ID: {doc.get("id", "")}')
            content = doc.get('content', '')
            print(f'  内容长度: {len(content) if content else 0} 字符')
            if content:
                # 检查是否包含 ccfa 相关内容
                if 'ccfa' in content.lower() or 'CCF-A' in content or 'A类' in content:
                    print('  包含 CCF-A 相关内容: 是')
                else:
                    print('  包含 CCF-A 相关内容: 否')
                print(f'  内容预览: {content[:300]}...')
    
    # 测试召回
    print(f'\n--- 召回测试 (ccfa) ---')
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
        
        for i, r in enumerate(result.get('results', [])[:3]):
            print(f'\n  结果 {i+1}:')
            print(f'    分数: {r.get("score", 0)}')
            print(f'    内容: {r.get("content", "")[:150]}...')
