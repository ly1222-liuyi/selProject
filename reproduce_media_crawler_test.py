
import asyncio
import sys
import os
import logging

# Add project root to path
sys.path.append(os.getcwd())

from app.services.media_crawler import MediaCrawlerService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_search():
    service = MediaCrawlerService()
    keyword = "media:河北大学"
    # Remove prefix if service doesn't handle it (service expects raw keyword usually, but let's check input)
    # The frontend usually strips 'media:' or sets specific platform
    
    clean_keyword = "河北大学"
    
    print(f"Testing search for: {clean_keyword}")
    
    def callback(msg):
        print(f"[Callback] {msg}")
        
    try:
        results = await service.search(
            clean_keyword,
            platforms=["xhs"],
            max_per_platform=5,
            progress_callback=callback
        )
        print(f"Found {len(results)} results")
        for res in results:
            print(f"- {res.title} ({res.url})")
            
    except Exception as e:
        print(f"\n[ERROR] Search failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_search())
