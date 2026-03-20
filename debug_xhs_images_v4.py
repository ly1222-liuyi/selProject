import asyncio
import sys
import os
import json
import logging

# Add project root to path
sys.path.append(os.getcwd())

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

from app.services.media_crawler import _search_xhs_multi_page

async def test_crawl():
    keyword = "河北大学值得报考吗"
    print(f"Searching for keyword: {keyword}")
    
    try:
        results = await _search_xhs_multi_page(keyword, max_results=5)
        
        if results:
            print(f"\nFound {len(results)} results.")
            first_item = results[0]
            print(f"First Item Title: {first_item.title}")
            print(f"First Item Images: {first_item.images}")
            
            non_empty_images = [r for r in results if r.images]
            print(f"Items with images: {len(non_empty_images)}")
            
        else:
            print("No results found.")

    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_crawl())
