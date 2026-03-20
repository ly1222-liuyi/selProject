import json
try:
    with open('scan_status.json', 'r', encoding='utf-16') as f:
        data = json.load(f)
        print(f"Scanned Pages List: {data.get('scanned_pages_list')}")
        print(f"Pages Scanned Count: {data.get('pages_scanned')}")
except Exception as e:
    print(f"Error: {e}")
