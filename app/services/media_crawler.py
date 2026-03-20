"""
MediaCrawler 服务
提供小红书等平台的内容搜索和爬取功能

重构版本：
- 所有阻塞操作在独立线程中运行
- 多页搜索在同一浏览器会话中完成
- 集成 OCR 功能提取图片中的文字
"""

import asyncio
import logging
import sys
from typing import List, Optional, Callable
from dataclasses import dataclass, field

import httpx
import os

from app.services.xhs_login import load_cookies, get_cookie_dict, get_cookie_string, clear_cookies
from app.services.xhs_sign import sign_with_playwright, generate_search_id, XHSHeaders

logger = logging.getLogger(__name__)


@dataclass
class MediaContent:
    """媒体内容数据类"""
    title: str
    content: str
    url: str
    platform: str
    author: str = ""
    note_id: str = ""
    xsec_token: str = ""
    images: List[str] = field(default_factory=list)
    stats: dict = field(default_factory=dict)


async def _get_note_detail(
    page_obj,
    note_id: str,
    xsec_token: str,
    cookie_string: str,
    a1: str
) -> dict:
    """
    获取笔记详情
    
    Args:
        page_obj: Playwright页面对象
        note_id: 笔记ID
        xsec_token: 安全令牌
        cookie_string: Cookie字符串
        a1: a1 cookie值
    
    Returns:
        笔记详情数据
    """
    try:
        uri = "/api/sns/web/v1/feed"
        
        data = {
            "source_note_id": note_id,
            "image_formats": ["jpg", "webp", "avif"],
            "extra": {"need_body_topic": 1},
            "xsec_source": "pc_search",
            "xsec_token": xsec_token
        }
        
        # 获取签名
        signs = await sign_with_playwright(page_obj, uri, data, a1, "POST")
        headers = XHSHeaders.get_headers(cookie_string, signs)
        
        url = "https://edith.xiaohongshu.com" + uri
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=data, timeout=30)
            result = response.json()
            
            if result.get("success"):
                items = result.get("data", {}).get("items", [])
                if items:
                    return items[0].get("note_card", {})
            else:
                logger.warning(f"获取笔记详情失败 ({note_id}): {result.get('msg')}")
            
            return {}
            
    except Exception as e:
        logger.error(f"获取笔记详情异常 ({note_id}): {e}")
        return {}


def _extract_all_images(note_detail: dict) -> List[str]:
    """
    从笔记详情中提取所有图片URL
    
    Args:
        note_detail: 笔记详情数据
    
    Returns:
        图片URL列表
    """
    image_urls = []
    
    # 方法1：从 image_list 获取（图文笔记）
    image_list = note_detail.get("image_list", [])
    for img in image_list:
        # 尝试多个可能的URL字段
        url = (
            img.get("url_default", "") or
            img.get("url", "") or
            img.get("url_pre", "") or
            img.get("trace_id", "")
        )
        
        # 如果是trace_id，需要构造完整URL
        if url and not url.startswith("http"):
            url = f"https://sns-img-qc.xhscdn.com/{url}"
        
        if url and url.startswith("http"):
            image_urls.append(url)
    
    # 方法2：从 cover 获取封面（如果image_list为空）
    if not image_urls:
        cover = note_detail.get("cover", {})
        if cover:
            cover_url = cover.get("url_default", "") or cover.get("url", "")
            # 尝试从 info_list 获取
            if not cover_url:
                info_list = cover.get("info_list", [])
                if info_list:
                    cover_url = info_list[0].get("url", "")
            if cover_url:
                image_urls.append(cover_url)
    
    return image_urls


async def _search_xhs_multi_page(
    keyword: str,
    max_results: int = 100,
    progress_callback: Callable[[str], None] = None
) -> List[MediaContent]:
    """
    小红书多页搜索核心逻辑
    在同一个浏览器会话中完成所有页面的搜索
    增强版：获取详情页，提取所有图片
    """
    platform = "xhs"
    
    # 加载 Cookie
    cookies = load_cookies(platform)
    if not cookies:
        if progress_callback: progress_callback("错误: 未检测到登录Cookie")
        raise Exception("小红书未登录，请先扫码登录")
    
    cookie_dict = get_cookie_dict(cookies)
    cookie_string = get_cookie_string(cookies)
    
    playwright = None
    browser = None
    
    import random
    
    try:
        if progress_callback: progress_callback("启动浏览器引擎...")
        from playwright.async_api import async_playwright
        
        playwright = await async_playwright().start()
        
        # 尝试 CDP 模式连接到用户的 Chrome 浏览器
        cdp_url = "http://127.0.0.1:9222"
        use_cdp = False
        
        try:
            browser = await playwright.chromium.connect_over_cdp(cdp_url)
            use_cdp = True
            logger.info("成功通过 CDP 连接到本地 Chrome 浏览器")
            if progress_callback: progress_callback("已连接到本地浏览器...")
        except Exception as cdp_error:
            logger.warning(f"CDP 连接失败 ({cdp_error})，回退到普通模式...")
            browser = await playwright.chromium.launch(
                headless=False,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-infobars',
                    '--start-maximized',
                    '--disable-extensions',
                    '--window-size=1920,1080',
                ]
            )
        
        # 设置上下文和页面
        if use_cdp:
            contexts = browser.contexts
            if contexts:
                context = contexts[0]
                pages = context.pages
                if pages:
                    page_obj = pages[0]
                else:
                    page_obj = await context.new_page()
            else:
                context = await browser.new_context()
                page_obj = await context.new_page()
        else:
            state_file = os.path.join("data", "cookies", f"{platform}_storage_state.json")
            context_options = {
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
                'viewport': {'width': 1920, 'height': 1080},
                'device_scale_factor': 1,
                'is_mobile': False,
                'has_touch': False,
                'locale': 'zh-CN',
                'timezone_id': 'Asia/Shanghai',
                'permissions': ['geolocation'],
                'geolocation': {'latitude': 39.9042, 'longitude': 116.4074}
            }

            if os.path.exists(state_file):
                context_options['storage_state'] = state_file
                
            context = await browser.new_context(**context_options)
            
            if 'storage_state' not in context_options:
                await context.add_cookies(cookies)
            
            page_obj = await context.new_page()
            
            # 注入 stealth 脚本
            stealth_js_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "libs", "stealth.min.js")
            if os.path.exists(stealth_js_path):
                await context.add_init_script(path=stealth_js_path)
            else:
                logger.warning(f"stealth.min.js 不存在: {stealth_js_path}")
        
        # 访问首页激活环境
        if progress_callback: progress_callback("初始化签名环境...")
        await page_obj.goto("https://www.xiaohongshu.com", wait_until='domcontentloaded')
        
        delay = random.uniform(2, 4)
        await asyncio.sleep(delay)
        
        await page_obj.mouse.move(random.randint(100, 800), random.randint(100, 600))
        
        # 生成本次搜索会话的 search_id
        session_search_id = generate_search_id()
        logger.info(f"开始搜索会话: keyword='{keyword}', search_id={session_search_id}, max_results={max_results}")
        
        all_results = []
        page = 1
        page_size = 20
        max_pages = (max_results + page_size - 1) // page_size  # 向上取整
        max_pages = min(max_pages, 10)  # 最多 10 页
        
        uri = "/api/sns/web/v1/search/notes"
        a1 = cookie_dict.get("a1", "")
        
        while len(all_results) < max_results and page <= max_pages:
            if progress_callback: 
                progress_callback(f"搜索第 {page}/{max_pages} 页...")
            
            data = {
                "keyword": keyword,
                "page": page,
                "page_size": page_size,
                "search_id": session_search_id,
                "sort": "general",
                "note_type": 0,
            }
            
            # 获取签名 (复用同一个页面对象)
            signs = await sign_with_playwright(page_obj, uri, data, a1, "POST")
            headers = XHSHeaders.get_headers(cookie_string, signs)
            
            url = "https://edith.xiaohongshu.com" + uri
            
            async with httpx.AsyncClient() as client:
                response = await client.post(url, headers=headers, json=data, timeout=30)
                result = response.json()
                
                if not result.get("success"):
                    error_msg = result.get("msg", "未知错误")
                    logger.error(f"搜索API返回错误 (page={page}): {error_msg}")
                    
                    if any(k in error_msg for k in ["没有权限", "登录", "Unauthorized", "账号异常", "风险", "3001"]):
                        clear_cookies(platform)
                        raise Exception(f"登录已失效或账号异常({error_msg})，请重新扫码登录")
                    
                    # 非致命错误，跳过这一页继续
                    page += 1
                    continue
                
                items = result.get("data", {}).get("items", [])
                has_more = result.get("data", {}).get("has_more", False)
                
                logger.info(f"第 {page} 页返回 {len(items)} 条结果, has_more={has_more}")
                
                if not items:
                    logger.info(f"第 {page} 页无结果，搜索结束")
                    break
                
                # 解析结果
                for item in items:
                    note_card = item.get("note_card", {})
                    user = note_card.get("user", {})
                    interact_info = note_card.get("interact_info", {})
                    note_id = item.get("id", "")
                    xsec_token = item.get("xsec_token", "")
                    
                    # 🔥 获取笔记详情（获取所有图片）
                    note_detail = await _get_note_detail(
                        page_obj,
                        note_id,
                        xsec_token,
                        cookie_string,
                        a1
                    )
                    
                    # 🔥 提取所有图片
                    all_images = _extract_all_images(note_detail) if note_detail else []
                    
                    # 如果详情页没有图片，回退到搜索结果的封面
                    if not all_images:
                        cover = note_card.get("cover", {})
                        if cover:
                            cover_url = cover.get("url_default", "") or cover.get("url", "")
                            if not cover_url:
                                info_list = cover.get("info_list", [])
                                if info_list:
                                    cover_url = info_list[0].get("url", "")
                            if cover_url:
                                all_images.append(cover_url)
                    
                    # 增强内容提取逻辑
                    raw_title = note_card.get("title", "") or note_card.get("display_title", "")
                    raw_desc = note_card.get("desc", "")
                    
                    # 🔥 如果详情页有更完整的内容，使用详情页的
                    if note_detail:
                        detail_title = note_detail.get("title", "") or note_detail.get("display_title", "")
                        detail_desc = note_detail.get("desc", "")
                        
                        # 使用更长的内容
                        if len(detail_title) > len(raw_title):
                            raw_title = detail_title
                        if len(detail_desc) > len(raw_desc):
                            raw_desc = detail_desc
                    
                    # 1. 标题自动回退策略
                    final_title = raw_title
                    if not final_title:
                        # 如果标题为空，尝试从描述中截取前20个字
                        final_title = raw_desc[:20].strip() if raw_desc else "无标题笔记"
                    
                    # 2. 组合最终内容
                    content_parts = []
                    
                    # 添加标题（如果与描述不重复）
                    if final_title and final_title != "无标题笔记":
                        content_parts.append(f"# {final_title}")
                    
                    # 添加描述（主要文字内容）
                    if raw_desc and raw_desc.strip():
                        content_parts.append(raw_desc.strip())
                    
                    # 添加图片信息（作为补充）
                    if all_images:
                        content_parts.append(f"\n[本笔记包含 {len(all_images)} 张图片]")
                        # 不再列出所有图片URL，让OCR处理
                    
                    # 组合内容
                    final_content = "\n\n".join(content_parts)
                    
                    # 3. 确保内容不为空（防止向量化失败）
                    if not final_content.strip():
                        final_content = "该笔记内容为空"
                    
                    # 记录日志以便调试
                    logger.info(
                        f"笔记 {note_id}: 标题='{final_title[:30]}', "
                        f"描述长度={len(raw_desc)}, 图片数={len(all_images)}"
                    )

                    content = MediaContent(
                        title=final_title,
                        content=final_content,
                        url=f"https://www.xiaohongshu.com/explore/{note_id}",
                        platform="xiaohongshu",
                        author=user.get("nickname", ""),
                        note_id=note_id,
                        xsec_token=xsec_token,
                        images=all_images,  # 🔥 使用完整的图片列表
                        stats={
                            "likes": interact_info.get("liked_count", 0),
                            "comments": interact_info.get("comment_count", 0),
                            "collects": interact_info.get("collected_count", 0),
                        }
                    )
                    all_results.append(content)
                
                if progress_callback:
                    progress_callback(f"已获取 {len(all_results)} 条结果")
                
                # 检查是否还有更多
                if not has_more:
                    logger.info("API 返回 has_more=False，搜索结束")
                    break
                
                page += 1
                
                # 页间延迟
                await asyncio.sleep(random.uniform(1, 2))
        
        logger.info(f"搜索完成，共获取 {len(all_results)} 条结果")
        return all_results[:max_results]

    except Exception as e:
        logger.error(f"搜索执行异常: {e}")
        raise e
    finally:
        if browser and not use_cdp:
            await browser.close()
        if playwright:
            await playwright.stop()


def _sync_multi_page_search(keyword: str, max_results: int = 100, progress_callback: Callable = None):
    """独立线程同步包装器 - 多页搜索"""
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    return asyncio.run(_search_xhs_multi_page(keyword, max_results, progress_callback))


class MediaCrawlerService:
    """
    MediaCrawler 服务 (重构版)
    多页搜索在同一浏览器会话中完成
    集成 OCR 功能提取图片中的文字
    """
    
    SUPPORTED_PLATFORMS = {
        'xhs': {'name': '小红书'},
        'douyin': {'name': '抖音'},
        'bilibili': {'name': 'B站'},
        'weibo': {'name': '微博'}
    }
    
    def __init__(self):
        """初始化 MediaCrawler 服务，包括 OCR 组件"""
        self.ocr_processor = None
        self._ocr_initialized = False
    
    async def _initialize_ocr(self):
        """
        初始化 OCR 组件（延迟初始化）
        
        如果 OCR 初始化失败，记录警告但不影响爬虫功能
        """
        if self._ocr_initialized:
            return
        
        self._ocr_initialized = True
        
        try:
            # 导入 OCR 组件
            from app.services.ocr import (
                OCRProcessor,
                PaddleOCREngine,
                OCRCache,
                OCRConfig
            )
            from app.config import config
            
            # 加载 OCR 配置
            ocr_config = OCRConfig.from_app_config(config)
            
            if not ocr_config.enabled:
                logger.info("OCR 功能已禁用")
                return
            
            logger.info("正在初始化 OCR 组件...")
            
            # 初始化 OCR 引擎
            if ocr_config.engine == 'paddleocr':
                engine = PaddleOCREngine(
                    lang=ocr_config.paddleocr_lang,
                    use_gpu=ocr_config.paddleocr_use_gpu,
                    use_angle_cls=ocr_config.paddleocr_use_angle_cls
                )
            elif ocr_config.engine == 'tesseract':
                from app.services.ocr import TesseractOCREngine
                engine = TesseractOCREngine(
                    lang=ocr_config.tesseract_lang,
                    config=ocr_config.tesseract_config
                )
            else:
                logger.warning(f"不支持的 OCR 引擎: {ocr_config.engine}")
                return
            
            # 初始化引擎
            await engine.initialize()
            
            # 初始化缓存
            cache = OCRCache(
                cache_dir=ocr_config.cache_dir,
                expiration_days=ocr_config.cache_expiration_days
            )
            
            # 创建 OCR 处理器
            self.ocr_processor = OCRProcessor(engine, cache, ocr_config)
            
            logger.info(f"OCR 组件初始化成功: engine={ocr_config.engine}, threshold={ocr_config.text_threshold}")
            
        except ImportError as e:
            logger.warning(f"OCR 依赖未安装: {e}")
            logger.warning("OCR 功能将被禁用，爬虫功能不受影响")
        except Exception as e:
            logger.warning(f"OCR 初始化失败: {e}")
            logger.warning("OCR 功能将被禁用，爬虫功能不受影响")
            self.ocr_processor = None
    
    async def search(
        self,
        keyword: str,
        platforms: List[str] = None,
        max_per_platform: int = 100,
        progress_callback: Callable[[str], None] = None
    ) -> List[MediaContent]:
        
        if platforms is None:
            platforms = ["xhs"]
        
        # 确保 Windows 平台使用正确的事件循环策略
        if sys.platform == 'win32':
            try:
                asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
            except Exception:
                pass  # 如果已经设置，忽略错误
        
        # 初始化 OCR（如果尚未初始化）
        await self._initialize_ocr()
            
        all_results = []
        errors = []
        
        for platform in platforms:
            if platform == "xhs":
                try:
                    # 在独立线程中执行多页搜索
                    results = await asyncio.to_thread(
                        _sync_multi_page_search, 
                        keyword, 
                        max_per_platform,
                        progress_callback
                    )
                    all_results.extend(results)
                    
                except Exception as e:
                    err_msg = str(e)
                    logger.error(f"小红书搜索失败: {err_msg}")
                    errors.append(err_msg)
                    if progress_callback:
                        progress_callback(f"小红书搜索失败: {err_msg}")
            else:
                if progress_callback:
                    progress_callback(f"暂不支持平台: {platform}")
        
        # 如果没有结果且有错误，抛出错误
        if not all_results and errors:
            login_errors = [e for e in errors if "登录" in e or "账号" in e]
            if login_errors:
                raise Exception(login_errors[0])
            raise Exception(f"搜索失败: {'; '.join(errors)}")
        
        # OCR 处理（如果启用）
        if self.ocr_processor and all_results:
            if progress_callback:
                progress_callback("正在进行 OCR 文字识别...")
            
            logger.info(f"开始 OCR 处理，共 {len(all_results)} 条内容")
            
            processed_count = 0
            for i, content in enumerate(all_results):
                try:
                    # 处理每条内容
                    all_results[i] = await self.ocr_processor.process_content(content)
                    processed_count += 1
                    
                    # 定期更新进度
                    if progress_callback and (i + 1) % 5 == 0:
                        progress_callback(f"OCR 处理进度: {i + 1}/{len(all_results)}")
                        
                except Exception as e:
                    logger.error(f"OCR 处理失败 (content {i}): {e}")
                    # 继续处理下一条，不中断整个流程
                    continue
            
            # 获取并记录 OCR 指标
            metrics = self.ocr_processor.get_metrics()
            logger.info(
                f"OCR 处理完成: 处理={metrics['images_processed']}张, "
                f"缓存={metrics['images_cached']}张, "
                f"失败={metrics['images_failed']}张, "
                f"缓存命中率={metrics['cache_hit_rate']:.1%}"
            )
            
            if progress_callback:
                progress_callback(f"OCR 处理完成，识别了 {metrics['images_processed']} 张图片")
            
        return all_results

    async def initialize(self, platform: str = None) -> bool:
        """初始化服务"""
        await self._initialize_ocr()
        return True

    async def close(self):
        """关闭服务，清理资源"""
        if self.ocr_processor and self.ocr_processor.engine:
            try:
                await self.ocr_processor.engine.close()
                logger.info("OCR 引擎已关闭")
            except Exception as e:
                logger.warning(f"关闭 OCR 引擎时出错: {e}")

