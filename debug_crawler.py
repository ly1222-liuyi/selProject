import asyncio
import logging
import sys
from app.services.security_scanner import SecurityScanner

# Pre-configure logging
logging.basicConfig(level=logging.INFO)
root = logging.getLogger()
root.setLevel(logging.INFO)

async def test_crawl():
    domain = "cs.hbu.edu.cn"
    print(f"Starting debug crawl for {domain}...")
    
    async def progress_callback(data):
        print(f"Callback: Pages Scanned: {data.get('pages_scanned')}, Current: {data.get('current_url')}", flush=True)

    scanner = SecurityScanner()
    try:
        result = await scanner.scan_site(
            domain=domain,
            max_pages=20, # Limit to 20 for debug
            check_external_links=False,
            include_subdomains=False,
            enhanced_mode=False,
            progress_callback=progress_callback
        )
        print(f"\nFinal Result: {result.status}")
        print(f"Pages Scanned: {result.pages_scanned}")
        print("Scanned URLs:")
        for res in result.search_results:
            print(f" - {res['url']} ({res['title']})")
            
    except Exception as e:
        print(f"Crawl failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_crawl())
