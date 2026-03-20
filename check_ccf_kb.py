import requests
import json

# 获取所有知识库
r = requests.get('http://localhost:8000/api/knowledge-bases')
kbs = r.json()

# 找到目标知识库
for kb in kbs:
    if '计算机学会' in kb['name']:
        kb_id = kb['id']
        print(f'知识库: {kb["name"]}')
        print(f'ID: {kb_id}')
        print(f'文档数量: {kb["documentCount"]}')
        
        # 检查状态
        r = requests.get(f'http://localhost:8000/api/knowledge-bases/{kb_id}/vectorize/status')
        status = r.json()
        print(f'向量化状态: {json.dumps(status, ensure_ascii=False, indent=2)}')
        print()
