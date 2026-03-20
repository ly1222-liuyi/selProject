"""
快速检查小红书内容提取
"""

import asyncio
import sys

async def quick_check():
    print("\n" + "=" * 60)
    print("小红书内容提取快速检查")
    print("=" * 60)
    
    print("\n请确认以下事项：")
    print("1. 已登录小红书账号")
    print("2. 后端服务正在运行")
    print("\n开始测试...\n")
    
    try:
        from app.services.media_crawler import MediaCrawlerService
        
        service = MediaCrawlerService()
        
        # 测试搜索
        keyword = "河北大学"
        print(f"搜索关键词: {keyword}")
        print("获取3条结果进行测试...\n")
        
        results = await service.search(
            keyword=keyword,
            platforms=["xhs"],
            max_per_platform=3,
            progress_callback=lambda msg: print(f"  → {msg}")
        )
        
        print(f"\n{'=' * 60}")
        print(f"✓ 成功获取 {len(results)} 条结果")
        print(f"{'=' * 60}\n")
        
        # 分析每条结果
        has_text_count = 0
        no_text_count = 0
        
        for i, item in enumerate(results, 1):
            print(f"\n【笔记 {i}】")
            print(f"标题: {item.title}")
            print(f"作者: {item.author}")
            
            # 检查内容
            content_clean = item.content.replace("[图片内容]", "").replace("图片", "").replace("#", "").strip()
            content_length = len(content_clean)
            
            print(f"文字内容长度: {content_length} 字符")
            
            if content_length > 50:
                has_text_count += 1
                print("✓ 包含文字内容")
                print(f"内容预览: {content_clean[:100]}...")
            else:
                no_text_count += 1
                print("✗ 文字内容较少或为空")
                if item.images:
                    print(f"  包含 {len(item.images)} 张图片")
                    print("  → 可能是图文笔记，文字在图片中")
        
        # 总结
        print(f"\n{'=' * 60}")
        print("检查结果总结:")
        print(f"{'=' * 60}")
        print(f"包含文字内容: {has_text_count} 条")
        print(f"文字较少/为空: {no_text_count} 条")
        
        if no_text_count > 0:
            print(f"\n⚠ 建议:")
            print("  1. 这些笔记可能是图文笔记，文字在图片中")
            print("  2. 需要OCR功能才能提取图片中的文字")
            print("  3. 或者尝试其他关键词搜索文字笔记")
        
        if has_text_count > 0:
            print(f"\n✓ 内容提取功能正常")
            print("  已成功提取文字内容")
        
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        
        print("\n可能的原因:")
        print("  1. 未登录小红书账号 - 请先运行登录")
        print("  2. Cookie已过期 - 请重新登录")
        print("  3. 网络连接问题")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(quick_check())
