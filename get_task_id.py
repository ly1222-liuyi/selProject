import requests
import json

try:
    response = requests.get('http://localhost:8000/api/crawler-management/tasks', params={'page_size': 100})
    data = response.json()
    for task in data.get('tasks', []):
        print(f"Name: {task['name']}, ID: {task['id']}, Type: {task['task_type']}")
except Exception as e:
    print(f"Error: {e}")
