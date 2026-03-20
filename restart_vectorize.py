import requests
import json
import time

kb_id = '1767522384961'

print(f'重新启动知识库 {kb_id} 的向量化...')

# 1. 检查知识库状态
r = requests.get(f'http://localhost:8000/api/knowledge-bases/{kb_id}')
kb = r.json()
print(f'知识库: {kb["name"]}')
print(f'文档数量: {kb["documentCount"]}')

# 2. 启动向量化
print('\n启动向量化...')
r = requests.post(f'http://localhost:8000/api/knowledge-bases/{kb_id}/vectorize/start')
result = r.json()
print(f'启动结果: {json.dumps(result, ensure_ascii=False, indent=2)}')

if result.get('success'):
    # 3. 轮询状态
    print('\n轮询状态...')
    for i in range(30):
        time.sleep(1)
        r = requests.get(f'http://localhost:8000/api/knowledge-bases/{kb_id}/vectorize/status')
        status = r.json()
        stage = status.get('status', 'unknown')
        percentage = status.get('percentage', 0)
        message = status.get('message', '')
        print(f'[{i+1}] {stage}: {percentage:.1f}% - {message[:60]}')
        
        if stage in ['completed', 'failed']:
            break
