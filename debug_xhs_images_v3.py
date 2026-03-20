import asyncio
import sys
import os
import json

# Add project root to path
sys.path.append(os.getcwd())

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
            
            # Since we can't easily access the raw JSON from the Result object (it's already parsed),
            # we rely on the parsed 'images' field. 
            # If it's empty, we need to know why.
            # But wait, I can modify the service to print raw data, OR I can just look at the list.
            
            non_empty_images = [r for r in results if r.images]
            print(f"Items with images: {len(non_empty_images)}")
            
            if non_empty_images:
                print("Sample Image URL from first valid item:")
                print(non_empty_images[0].images[0])
            else:
                print("No images found in any results.")

    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_crawl())
