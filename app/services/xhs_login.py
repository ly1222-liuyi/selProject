"""
小红书扫码登录模块

基于 MediaCrawler 项目实现，使用 Playwright 扫码登录并保存 Cookie
"""

import asyncio
import json
import os
import logging
from typing import Dict, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

# 配置独立日志便于调试
try:
    log_dir = Path(__file__).parent.parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "xhs_login.log"
    
    # 避免重复添加 Handler
    if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
        file_handler = logging.FileHandler(log_file, encoding='utf-8', mode='a')
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(file_handler)
        logger.setLevel(logging.INFO)
except Exception as e:
    print(f"Failed to setup file logging: {e}")

# Cookie 存储路径
COOKIE_DIR = Path(__file__).parent.parent.parent / "data" / "cookies"
XHS_COOKIE_FILE = COOKIE_DIR / "xhs_cookies.json"


def ensure_cookie_dir():
    """确保 Cookie 目录存在"""
    COOKIE_DIR.mkdir(parents=True, exist_ok=True)


def save_cookies(cookies: list, platform: str = "xhs"):
    """保存 Cookie 到文件"""
    ensure_cookie_dir()
    cookie_file = COOKIE_DIR / f"{platform}_cookies.json"
    with open(cookie_file, "w", encoding="utf-8") as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)
    logger.info(f"Cookies saved to {cookie_file}")


def load_cookies(platform: str = "xhs") -> Optional[list]:
    """从文件加载 Cookie"""
    cookie_file = COOKIE_DIR / f"{platform}_cookies.json"
    if cookie_file.exists():
        with open(cookie_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def clear_cookies(platform: str = "xhs"):
    """清除 Cookie 文件"""
    cookie_file = COOKIE_DIR / f"{platform}_cookies.json"
    if cookie_file.exists():
        try:
            os.remove(cookie_file)
            logger.info(f"已清除 {platform} 的 Cookie 文件")
            import traceback
            logger.info(f"清除操作调用栈: \n{traceback.format_exc()}")
        except Exception as e:
            logger.error(f"清除 Cookie 失败: {e}")


def get_cookie_dict(cookies: list) -> Dict[str, str]:
    """将 Cookie 列表转换为字典"""
    return {cookie["name"]: cookie["value"] for cookie in cookies}


def get_cookie_string(cookies: list) -> str:
    """将 Cookie 列表转换为字符串"""
    return "; ".join([f"{c['name']}={c['value']}" for c in cookies])


async def check_login_state(platform: str = "xhs") -> bool:
    """检查登录状态是否有效"""
    cookies = load_cookies(platform)
    if not cookies:
        return False
    
    # 检查关键 Cookie 是否存在
    cookie_dict = get_cookie_dict(cookies)
    if platform == "xhs":
        # 小红书需要 a1 和 web_session
        has_a1 = "a1" in cookie_dict
        has_session = "web_session" in cookie_dict
        logger.info(f"检查登录状态: a1={has_a1}, web_session={has_session}")
        return has_session # 暂时只检查 session，a1虽然重要但由签名模块处理
    
    return False


async def _login_logic(platform: str, headless: bool) -> Tuple[bool, str]:
    """实际的登录逻辑（异步），运行在独立线程的新ProactorLoop中"""
    try:
        from playwright.async_api import async_playwright
        
        platform_urls = {
            "xhs": "https://www.xiaohongshu.com",
            "douyin": "https://www.douyin.com",
            "bilibili": "https://www.bilibili.com",
            "weibo": "https://weibo.com"
        }
        
        if platform not in platform_urls:
            return False, f"不支持的平台: {platform}"
        
        url = platform_urls[platform]
        
        async with async_playwright() as p:
            logger.info(f"启动浏览器进行 {platform} 登录 (独立线程)...")
            
            # 使用系统安装的 Chrome 或者 Chromium
            browser = await p.chromium.launch(
                headless=headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-infobars',
                    '--start-maximized',
                    '--disable-extensions',
                    '--window-size=1920,1080',
                ]
            )
            
            try:
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080},
                    device_scale_factor=1,
                    is_mobile=False,
                    has_touch=False,
                    locale='zh-CN',
                    timezone_id='Asia/Shanghai',
                    permissions=['geolocation'],
                    geolocation={'latitude': 39.9042, 'longitude': 116.4074}
                )
                
                page = await context.new_page()
                
                # 应用 playwright-stealth
                from playwright_stealth import Stealth
                stealth = Stealth()
                await stealth.apply_stealth_async(page)
                
                logger.info(f"访问 {url}...")
                await page.goto(url, wait_until='domcontentloaded')
                await asyncio.sleep(2)
                
                if platform == "xhs":
                    try:
                        login_btn = await page.query_selector('.login-btn, [class*="login"]')
                        if login_btn:
                            await login_btn.click()
                            await asyncio.sleep(1)
                    except:
                        pass
                
                logger.info("请在浏览器中扫码登录...登录成功后系统会自动保存Cookie")
                
                max_wait = 180
                check_interval = 2
                waited = 0
                
                while waited < max_wait:
                    await asyncio.sleep(check_interval)
                    waited += check_interval
                    
                    cookies = await context.cookies()
                    cookie_dict = get_cookie_dict(cookies)
                    
                    login_success = False
                    if platform == "xhs":
                        has_a1 = "a1" in cookie_dict
                        has_session = "web_session" in cookie_dict
                        has_sso = "customer-sso-sid" in cookie_dict
                        
                        # 检查登录弹窗是否还存在
                        has_visible_login = False
                        try:
                            # 检查常见的登录容器或按钮
                            login_elements = await page.query_selector_all('.login-container, .login-box, .login-modal, .login-btn')
                            for elem in login_elements:
                                if await elem.is_visible():
                                    has_visible_login = True
                                    break
                        except:
                            pass

                        if waited % 4 == 0:
                            logger.info(f"等待登录... ({waited}/{max_wait}s) session={has_session}, sso={has_sso}, login_ui_visible={has_visible_login}")

                        # 判定逻辑：
                        # 1. 如果有 SSO Cookie，直接成功
                        # 2. 或者：有 Session + 无登录弹窗 + 至少等待了5秒 (防止页面刚加载还没弹出登录框就误判)
                        if has_sso:
                            login_success = True
                        elif has_session and not has_visible_login and waited > 5:
                            login_success = True
                            
                    elif platform == "douyin":
                        login_success = "sessionid" in cookie_dict
                    elif platform == "bilibili":
                        login_success = "SESSDATA" in cookie_dict
                    elif platform == "weibo":
                        login_success = "SUB" in cookie_dict
                    
                    if login_success:
                        logger.info(f"{platform} 登录成功！")
                        save_cookies(cookies, platform)
                        
                        # 使用 Playwright 原生 storage_state 保存完整状态 (Cookies + LocalStorage)
                        try:
                            state_file = os.path.join(COOKIE_DIR, f"{platform}_storage_state.json")
                            await context.storage_state(path=state_file)
                            logger.info(f"Full storage state saved to {state_file}")
                        except Exception as e:
                            logger.error(f"保存 Storage State 失败: {e}")

                        await browser.close()
                        return True, f"{platform} 登录成功，状态已保存"
                
                await browser.close()
                return False, "登录超时，未检测到有效Cookie"
                
            except Exception as e:
                await browser.close()
                raise e

    except Exception as e:
        import traceback
        logger.error(f"逻辑执行异常: {e}\n{traceback.format_exc()}")
        return False, f"登录执行异常: {str(e)}"

def _login_sync_wrapper(platform: str, headless: bool) -> Tuple[bool, str]:
    """同步包装器，运行在独立线程中"""
    import asyncio
    import sys
    
    # 强制在独立线程中使用 ProactorEventLoop (Windows必须)
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    return asyncio.run(_login_logic(platform, headless))


async def login_with_qrcode(platform: str = "xhs", headless: bool = False) -> Tuple[bool, str]:
    """
    启动浏览器显示二维码，等待用户扫码登录
    (使用 asyncio.to_thread 在独立线程运行，避免 Windows EventLoop 冲突)
    """
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        return False, "Playwright 未安装，请运行: pip install playwright && playwright install chromium"

    logger.info(f"正在独立线程中启动 Playwright ({platform})...")
    return await asyncio.to_thread(_login_sync_wrapper, platform, headless)


async def get_browser_context(platform: str = "xhs"):
    """
    获取已登录的浏览器上下文
    
    Returns:
        (browser, context, page) 或 None
    """
    cookies = load_cookies(platform)
    if not cookies:
        return None, None, None
    
    try:
        from playwright.async_api import async_playwright
        
        p = await async_playwright().start()
        browser = await p.chromium.launch(
            headless=True,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        )
        
        # 注入隐藏自动化特征
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        """)
        
        # 加载 Cookie
        await context.add_cookies(cookies)
        
        page = await context.new_page()
        
        return browser, context, page
        
    except Exception as e:
        logger.error(f"创建浏览器上下文失败: {e}")
        return None, None, None


# CLI 测试入口
if __name__ == "__main__":
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    platform = sys.argv[1] if len(sys.argv) > 1 else "xhs"
    print(f"开始 {platform} 扫码登录...")
    print("请在弹出的浏览器窗口中扫码登录")
    
    success, message = asyncio.run(login_with_qrcode(platform))
    print(f"结果: {message}")
