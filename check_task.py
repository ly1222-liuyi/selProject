import json
import sys

try:
    with open('tasks.json', 'r', encoding='utf-16') as f:
        data = json.load(f)
        for t in data['tasks']:
            if t['id'] == '5ee0d117-01c4-437d-b988-a4daf8397a22':
                print(f"Task: {t['name']}")
                print(f"Status: {t['status']}")
                print(f"Target: {t['target_url']}")
                sys.exit(0)
        print("Task not found")
except Exception as e:
    print(f"Error: {e}")
