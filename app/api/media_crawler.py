"""
MediaCrawler API 端点

提供 MediaCrawler 登录、状态检查、搜索等 API
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List
import asyncio
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/media-crawler", tags=["MediaCrawler"])


# ============================================================================
# 请求/响应模型
# ============================================================================

class LoginRequest(BaseModel):
    """登录请求"""
    platform: str = Field("xhs", description="平台: xhs, douyin, bilibili, weibo")


class LoginResponse(BaseModel):
    """登录响应"""
    success: bool
    message: str
    platform: str
    login_required: bool = False


class LoginStatusResponse(BaseModel):
    """登录状态响应"""
    platform: str
    logged_in: bool
    message: str


class SearchRequest(BaseModel):
    """搜索请求"""
    keyword: str = Field(..., description="搜索关键词")
    platforms: Optional[List[str]] = Field(None, description="平台列表，默认 ['xhs']")
    max_results: int = Field(20, description="每个平台最大结果数", ge=1, le=50)


class MediaContentItem(BaseModel):
    """媒体内容项"""
    title: str
    content: str
    url: str
    platform: str
    author: str
    note_id: str = ""
    likes: int = 0
    comments: int = 0
    images: List[str] = []


class SearchResponse(BaseModel):
    """搜索响应"""
    success: bool
    message: str
    keyword: str
    total: int
    results: List[MediaContentItem]


# ============================================================================
# API 端点
# ============================================================================

@router.get("/login-status/{platform}", response_model=LoginStatusResponse)
async def check_login_status(platform: str = "xhs"):
    """
    检查平台登录状态
    
    Args:
        platform: 平台名称 (xhs, douyin, bilibili, weibo)
    """
    from app.services.xhs_login import check_login_state
    
    try:
        logged_in = await check_login_state(platform)
        
        platform_names = {
            "xhs": "小红书",
            "douyin": "抖音",
            "bilibili": "B站",
            "weibo": "微博"
        }
        
        name = platform_names.get(platform, platform)
        
        if logged_in:
            return LoginStatusResponse(
                platform=platform,
                logged_in=True,
                message=f"{name}已登录"
            )
        else:
            return LoginStatusResponse(
                platform=platform,
                logged_in=False,
                message=f"{name}未登录，请扫码登录"
            )
            
    except Exception as e:
        logger.error(f"检查登录状态失败: {e}")
        return LoginStatusResponse(
            platform=platform,
            logged_in=False,
            message=f"检查失败: {str(e)}"
        )


@router.post("/login", response_model=LoginResponse)
async def start_login(request: LoginRequest, background_tasks: BackgroundTasks):
    """
    启动扫码登录
    
    注意：此操作会打开一个浏览器窗口，用户需要在浏览器中扫码登录
    登录成功后会自动保存 Cookie
    """
    from app.services.xhs_login import login_with_qrcode
    
    platform = request.platform
    
    platform_names = {
        "xhs": "小红书",
        "douyin": "抖音",
        "bilibili": "B站",
        "weibo": "微博"
    }
    
    if platform not in platform_names:
        raise HTTPException(status_code=400, detail=f"不支持的平台: {platform}")
    
    name = platform_names[platform]
    
    try:
        # 直接执行登录（会打开浏览器窗口）
        # 注意：这是一个阻塞操作，需要用户扫码
        success, message = await login_with_qrcode(platform, headless=False)
        
        return LoginResponse(
            success=success,
            message=message,
            platform=platform,
            login_required=not success
        )
        
    except Exception as e:
        logger.error(f"启动登录失败: {e}")
        raise HTTPException(status_code=500, detail=f"启动登录失败: {str(e)}")


@router.post("/search", response_model=SearchResponse)
async def search_media(request: SearchRequest):
    """
    多平台搜索
    
    搜索指定关键词，返回多个平台的结果
    需要先完成对应平台的扫码登录
    """
    from app.services.media_crawler import MediaCrawlerService
    
    keyword = request.keyword
    platforms = request.platforms or ["xhs"]
    max_results = request.max_results
    
    try:
        service = MediaCrawlerService()
        
        def progress_callback(msg):
            logger.info(f"[MediaCrawler] {msg}")
        
        results = await service.search(
            keyword,
            platforms=platforms,
            max_per_platform=max_results,
            progress_callback=progress_callback
        )
        
        await service.close()
        
        # 转换结果
        items = [
            MediaContentItem(
                title=r.title,
                content=r.content[:500] if r.content else "",
                url=r.url,
                platform=r.platform,
                author=r.author,
                note_id=r.note_id,
                likes=r.stats.get('likes', 0),
                comments=r.stats.get('comments', 0),
                images=r.images[:3] if r.images else []
            )
            for r in results
        ]
        
        return SearchResponse(
            success=True,
            message=f"搜索完成，找到 {len(items)} 条结果",
            keyword=keyword,
            total=len(items),
            results=items
        )
        
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        
        # 检查是否是登录问题
        error_msg = str(e)
        if "未登录" in error_msg or "Cookie" in error_msg:
            return SearchResponse(
                success=False,
                message="请先扫码登录对应平台",
                keyword=keyword,
                total=0,
                results=[]
            )
        
        raise HTTPException(status_code=500, detail=f"搜索失败: {error_msg}")


@router.get("/supported-platforms")
async def get_supported_platforms():
    """获取支持的平台列表"""
    from app.services.xhs_login import check_login_state
    
    platforms = [
        {"id": "xhs", "name": "小红书", "icon": "🔴"},
        {"id": "douyin", "name": "抖音", "icon": "🎵"},
        {"id": "bilibili", "name": "B站", "icon": "📺"},
        {"id": "weibo", "name": "微博", "icon": "📱"},
    ]
    
    # 检查各平台登录状态
    for p in platforms:
        try:
            p["logged_in"] = await check_login_state(p["id"])
        except:
            p["logged_in"] = False
    
    return {
        "platforms": platforms,
        "default": "xhs"
    }
