"""
调试小红书API原始响应
直接打印API返回的原始JSON数据
"""

import asyncio
import sys
import json
import httpx
import os
import random

from app.services.xhs_login import load_cookies, get_cookie_dict, get_cookie_string
from app.services.xhs_sign import sign_with_playwright, generate_search_id, XHSHeaders

async def debug_raw_response():
    """调试原始API响应"""
    print("=" * 60)
    print("调试小红书API原始响应")
    print("=" * 60)
    
    platform = "xhs"
    keyword = "河北大学"
    
    # 加载 Cookie
    cookies = load_cookies(platform)
    if not cookies:
        print("错误: 未检测到登录Cookie，请先登录")
        return
    
    cookie_dict = get_cookie_dict(cookies)
    cookie_string = get_cookie_string(cookies)
    
    playwright = None
    browser = None
    
    try:
        print("\n启动浏览器...")
        from playwright.async_api import async_playwright
        
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(headless=False)
        
        state_file = os.path.join("data", "cookies", f"{platform}_storage_state.json")
        context_options = {
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'viewport': {'width': 1920, 'height': 1080}
        }
        
        if os.path.exists(state_file):
            context_options['storage_state'] = state_file
        
        context = await browser.new_context(**context_options)
        
        if 'storage_state' not in context_options:
            await context.add_cookies(cookies)
        
        page_obj = await context.new_page()
        
        # 访问首页
        print("访问小红书首页...")
        await page_obj.goto("https://www.xiaohongshu.com", wait_until='domcontentloaded')
        await asyncio.sleep(2)
        
        # 准备搜索请求
        uri = "/api/sns/web/v1/search/notes"
        a1 = cookie_dict.get("a1", "")
        search_id = generate_search_id()
        
        data = {
            "keyword": keyword,
            "page": 1,
            "page_size": 3,  # 只获取3条
            "search_id": search_id,
            "sort": "general",
            "note_type": 0,
        }
        
        print(f"\n搜索关键词: {keyword}")
        print("获取签名...")
        
        # 获取签名
        signs = await sign_with_playwright(page_obj, uri, data, a1, "POST")
        headers = XHSHeaders.get_headers(cookie_string, signs)
        
        url = "https://edith.xiaohongshu.com" + uri
        
        print("发送API请求...")
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=30)
            result = response.json()
        
        print("\n" + "=" * 60)
        print("API响应:")
        print("=" * 60)
        
        # 保存完整响应
        with open("xhs_raw_response.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"\n完整响应已保存到: xhs_raw_response.json")
        
        # 分析响应结构
        if result.get("success"):
            items = result.get("data", {}).get("items", [])
            print(f"\n获取到 {len(items)} 条笔记")
            
            if items:
                print("\n" + "=" * 60)
                print("第一条笔记的字段结构:")
                print("=" * 60)
                
                first_item = items[0]
                note_card = first_item.get("note_card", {})
                
                print("\n可用字段:")
                print(f"  - id: {first_item.get('id', 'N/A')}")
                print(f"  - model_type: {first_item.get('model_type', 'N/A')}")
                print(f"  - note_card 字段:")
                
                for key in note_card.keys():
                    value = note_card[key]
                    if isinstance(value, str):
                        preview = value[:50] + "..." if len(value) > 50 else value
                        print(f"    - {key}: {preview}")
                    elif isinstance(value, dict):
                        print(f"    - {key}: {{dict with {len(value)} keys}}")
                    elif isinstance(value, list):
                        print(f"    - {key}: [list with {len(value)} items]")
                    else:
                        print(f"    - {key}: {value}")
                
                # 重点检查内容字段
                print("\n" + "-" * 60)
                print("内容字段详情:")
                print("-" * 60)
                print(f"\ntitle: {note_card.get('title', 'N/A')}")
                print(f"\ndisplay_title: {note_card.get('display_title', 'N/A')}")
                print(f"\ndesc (前200字): {note_card.get('desc', 'N/A')[:200]}")
                
                # 检查是否有其他可能包含内容的字段
                if 'content' in note_card:
                    print(f"\ncontent: {note_card.get('content', 'N/A')[:200]}")
                if 'text' in note_card:
                    print(f"\ntext: {note_card.get('text', 'N/A')[:200]}")
                
        else:
            print(f"\nAPI返回失败: {result.get('msg', '未知错误')}")
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if browser:
            await browser.close()
        if playwright:
            await playwright.stop()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(debug_raw_response())
