import requests
try:
    print("Checking knowledge bases...")
    resp = requests.get("http://localhost:8000/api/knowledge-bases")
    print(f"KB List Status: {resp.status_code}")
    
    print("\nChecking vectorize status...")
    resp = requests.get("http://localhost:8000/api/knowledge-bases/default/vectorize/status")
    print(f"Vectorize Status: {resp.status_code}")
    print(f"Response: {resp.text}")
except Exception as e:
    print(f"Error: {e}")
