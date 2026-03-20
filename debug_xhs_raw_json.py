import asyncio
import sys
import os
import json

# Add project root to path
sys.path.append(os.getcwd())

from app.services.xhs_login import load_cookies, get_cookie_dict, get_cookie_string
from app.services.xhs_sign import sign_with_playwright, generate_search_id, XHSHeaders
import httpx

async def test_raw_api():
    keyword = "河北大学值得报考吗"
    print(f"Searching for keyword: {keyword}")
    
    platform = "xhs"
    cookies = load_cookies(platform)
    if not cookies:
        print("Not logged in!")
        return
    
    cookie_dict = get_cookie_dict(cookies)
    cookie_string = get_cookie_string(cookies)
    
    from playwright.async_api import async_playwright
    playwright = await async_playwright().start()
    
    try:
        browser = await playwright.chromium.launch(headless=False)
        context = await browser.new_context()
        await context.add_cookies(cookies)
        page = await context.new_page()
        await page.goto("https://www.xiaohongshu.com", wait_until='domcontentloaded')
        await asyncio.sleep(2)
        
        uri = "/api/sns/web/v1/search/notes"
        a1 = cookie_dict.get("a1", "")
        session_search_id = generate_search_id()
        data = {
            "keyword": keyword,
            "page": 1,
            "page_size": 3,
            "search_id": session_search_id,
            "sort": "general",
            "note_type": 0,
        }
        
        signs = await sign_with_playwright(page, uri, data, a1, "POST")
        headers = XHSHeaders.get_headers(cookie_string, signs)
        url = "https://edith.xiaohongshu.com" + uri
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=30)
            result = response.json()
            
            # Write full response to file
            with open("xhs_api_response.json", "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print("Full API response saved to xhs_api_response.json")
            
            if result.get("success"):
                items = result.get("data", {}).get("items", [])
                if items:
                    first_item = items[0]
                    note_card = first_item.get("note_card", {})
                    
                    print(f"\nnote_card keys: {list(note_card.keys())}")
                    
                    # Check cover
                    cover = note_card.get("cover", {})
                    print(f"\ncover keys: {list(cover.keys()) if cover else 'None'}")
                    if cover:
                        print(f"cover content: {json.dumps(cover, indent=2, ensure_ascii=False)}")
            else:
                print(f"API Error: {result.get('msg')}")
        
    finally:
        await browser.close()
        await playwright.stop()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_raw_api())
