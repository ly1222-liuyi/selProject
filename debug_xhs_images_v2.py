import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from app.services.media_crawler import _search_xhs_multi_page

async def test_crawl():
    keyword = "河北大学值得报考吗"
    print(f"Searching for keyword: {keyword}")
    
    try:
        results = await _search_xhs_multi_page(keyword, max_results=20)
        
        target_id = "67bd0bb3000000002803c434"
        found = False
        
        for item in results:
            if target_id in item.url:
                print("\n--- Target Note Found ---")
                print(f"Title: {item.title}")
                print(f"URL: {item.url}")
                print(f"Images Found: {len(item.images)}")
                for i, img in enumerate(item.images):
                    print(f"Image {i+1}: {img}")
                found = True
                break
        
        if not found:
            print(f"\nTarget note {target_id} not found in first 20 results.")
            # Print first result to check format
            if results:
                print(f"First result content sample: {results[0].images}")

    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_crawl())
