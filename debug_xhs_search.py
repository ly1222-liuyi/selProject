
import asyncio
import logging
import sys
from app.services.media_crawler import _search_xhs_multi_page

# Setup logging
logging.basicConfig(level=logging.INFO)

async def test_search():
    keyword = "河北大学"
    print(f"Testing search for: {keyword}")
    try:
        results = await _search_xhs_multi_page(keyword, max_results=5)
        for i, res in enumerate(results):
            print(f"\n--- Result {i+1} ---")
            print(f"Title: {res.title}")
            print(f"Content length: {len(res.content)}")
            print(f"Content preview: {res.content[:50]}...")
            print(f"Images: {len(res.images)}")
            print(f"Raw data check (implied): Title='{res.title}', Desc='{res.content}'")
            
            # Additional check logic mimicking the issue
            if not res.title:
                print("WARNING: Title is empty!")
            if not res.content:
                print("WARNING: Content is empty!")
                
    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_search())
