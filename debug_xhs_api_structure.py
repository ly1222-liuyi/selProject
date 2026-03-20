"""
调试小红书API返回的数据结构
查看所有可用字段，找出文字内容的位置
"""

import asyncio
import sys
import json
from app.services.media_crawler import _search_xhs_multi_page

async def debug_api_structure():
    """调试API数据结构"""
    print("=" * 60)
    print("调试小红书API数据结构")
    print("=" * 60)
    
    keyword = "河北大学"
    
    print(f"\n搜索关键词: {keyword}")
    print("正在获取数据...\n")
    
    try:
        # 直接调用底层搜索函数，获取原始数据
        results = await _search_xhs_multi_page(
            keyword=keyword,
            max_results=2,  # 只获取2条
            progress_callback=lambda msg: print(f"[进度] {msg}")
        )
        
        if results:
            print(f"\n获取到 {len(results)} 条结果\n")
            
            # 显示第一条结果的所有字段
            first = results[0]
            print("=" * 60)
            print("第一条结果的数据结构:")
            print("=" * 60)
            print(f"\n标题: {first.title}")
            print(f"内容长度: {len(first.content)} 字符")
            print(f"\n完整内容:")
            print("-" * 60)
            print(first.content)
            print("-" * 60)
            
            # 保存到文件以便详细查看
            debug_data = {
                "title": first.title,
                "content": first.content,
                "author": first.author,
                "url": first.url,
                "images": first.images,
                "stats": first.stats
            }
            
            with open("xhs_debug_output.json", "w", encoding="utf-8") as f:
                json.dump(debug_data, f, ensure_ascii=False, indent=2)
            
            print(f"\n详细数据已保存到: xhs_debug_output.json")
        else:
            print("未获取到结果")
            
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(debug_api_structure())
