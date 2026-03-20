import requests
import json

# 获取所有知识库
r = requests.get('http://localhost:8000/api/knowledge-bases')
kbs = r.json()

print('所有知识库:')
for kb in kbs:
    kb_id = kb['id']
    kb_name = kb['name']
    print(f'  - {kb_name} (ID: {kb_id})')
    
    # 检查每个知识库的向量化状态
    status_r = requests.get(f'http://localhost:8000/api/knowledge-bases/{kb_id}/vectorize/status')
    status = status_r.json()
    print(f'    状态: {status.get("status")}, 进度: {status.get("percentage", 0)}%')
    print(f'    消息: {status.get("message", "")}')
    print()
