
import requests
import json

BASE_URL = "http://localhost:8000/api/settings"

def test_get_visual_settings():
    print("Testing GET /visual...")
    try:
        response = requests.get(f"{BASE_URL}/visual")
        if response.status_code == 200:
            print("Success:", response.json())
        else:
            print(f"Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_update_visual_settings():
    print("\nTesting PUT /visual...")
    data = {
        "enabled": True,
        "provider": "paddleocr_vl",
        "api_base_url": "http://localhost:8000/api/ocr",
        "api_key": "test_key",
        "model_name": "PaddleOCR-VL-Test",
        "timeout": 60
    }
    try:
        response = requests.put(f"{BASE_URL}/visual", json=data)
        if response.status_code == 200:
            print("Success:", response.json())
        else:
            print(f"Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_connection():
    print("\nTesting POST /visual/test...")
    # Using a fake URL to expect failure or connection error, verifying the endpoint works
    data = {
        "provider": "paddleocr_vl",
        "api_base_url": "http://localhost:9999/fake",
        "enabled": True
    }
    try:
        response = requests.post(f"{BASE_URL}/visual/test", json=data)
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_get_visual_settings()
    test_update_visual_settings()
    test_connection()
