import asyncio
from app.services.media_crawler import MediaCrawlerService

async def test_crawl():
    service = MediaCrawlerService()
    url = "https://www.xiaohongshu.com/explore/67bd0bb3000000002803c434"
    print(f"Crawling URL: {url}")
    result = await service.crawl(url)
    
    if result:
        print("\n--- Crawl Result ---")
        print(f"Title: {result.title}")
        print(f"Images Found: {len(result.images)}")
        for i, img in enumerate(result.images):
            print(f"Image {i+1}: {img}")
    else:
        print("Crawl failed.")

if __name__ == "__main__":
    asyncio.run(test_crawl())
