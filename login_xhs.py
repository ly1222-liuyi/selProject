"""
独立的小红书扫码登录脚本
不依赖项目其他模块，可直接运行
"""

import asyncio
import json
import os
from pathlib import Path

# Cookie 存储路径
COOKIE_DIR = Path(__file__).parent / "data" / "cookies"


def ensure_cookie_dir():
    COOKIE_DIR.mkdir(parents=True, exist_ok=True)


def save_cookies(cookies: list, platform: str = "xhs"):
    ensure_cookie_dir()
    cookie_file = COOKIE_DIR / f"{platform}_cookies.json"
    with open(cookie_file, "w", encoding="utf-8") as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)
    print(f"✅ Cookies 已保存到 {cookie_file}")


def get_cookie_dict(cookies: list) -> dict:
    return {cookie["name"]: cookie["value"] for cookie in cookies}


async def login_xhs():
    """小红书扫码登录"""
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        print("❌ 请先安装 Playwright: pip install playwright && playwright install chromium")
        return False
    
    print("🚀 启动浏览器，请扫码登录小红书...")
    print("⏰ 登录成功后系统会自动保存 Cookie，最多等待 2 分钟")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,  # 必须显示浏览器让用户扫码
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1280, 'height': 800},
        )
        
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        """)
        
        page = await context.new_page()
        
        try:
            await page.goto("https://www.xiaohongshu.com", wait_until='domcontentloaded', timeout=60000)
            await asyncio.sleep(2)
            
            # 尝试点击登录
            try:
                login_btn = await page.query_selector('.login-btn, [class*="login"]')
                if login_btn:
                    await login_btn.click()
                    await asyncio.sleep(1)
            except:
                pass
            
            print("📱 请在浏览器中扫码登录...")
            
            # 等待登录
            max_wait = 120
            waited = 0
            
            while waited < max_wait:
                await asyncio.sleep(2)
                waited += 2
                
                cookies = await context.cookies()
                cookie_dict = get_cookie_dict(cookies)
                
                if "web_session" in cookie_dict or "customer-sso-sid" in cookie_dict:
                    print("✅ 登录成功！")
                    save_cookies(cookies, "xhs")
                    await browser.close()
                    return True
                
                print(f"⏳ 等待登录中... ({waited}/{max_wait}s)")
            
            print("❌ 登录超时")
            await browser.close()
            return False
            
        except Exception as e:
            print(f"❌ 登录出错: {e}")
            await browser.close()
            return False


if __name__ == "__main__":
    print("=" * 50)
    print("   小红书扫码登录")
    print("=" * 50)
    
    result = asyncio.run(login_xhs())
    
    if result:
        print("\n✅ 登录完成！现在可以使用 media:关键词 进行搜索了")
    else:
        print("\n❌ 登录失败，请重试")
