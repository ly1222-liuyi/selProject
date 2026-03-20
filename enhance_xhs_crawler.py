"""
增强小红书爬虫 - 获取完整图片列表

这个脚本演示如何：
1. 获取笔记详情
2. 提取所有图片
3. 使用OCR处理
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.media_crawler import MediaCrawlerService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_enhanced_crawler():
    """测试增强的爬虫"""
    
    print("=" * 80)
    print("测试增强的小红书爬虫")
    print("=" * 80)
    
    # 创建服务
    service = MediaCrawlerService()
    
    # 测试搜索
    keyword = "河北大学"
    max_results = 5
    
    print(f"\n搜索关键词: {keyword}")
    print(f"最大结果数: {max_results}")
    print()
    
    def progress_callback(msg):
        print(f"[进度] {msg}")
    
    try:
        # 执行搜索
        results = await service.search(
            keyword=keyword,
            platforms=["xhs"],
            max_per_platform=max_results,
            progress_callback=progress_callback
        )
        
        print(f"\n搜索完成，共获取 {len(results)} 条结果")
        print()
        
        # 显示结果
        for i, content in enumerate(results, 1):
            print(f"\n{'='*60}")
            print(f"结果 {i}/{len(results)}")
            print(f"{'='*60}")
            print(f"标题: {content.title}")
            print(f"URL: {content.url}")
            print(f"作者: {content.author}")
            print(f"图片数量: {len(content.images)}")
            
            if content.images:
                print(f"\n图片列表:")
                for j, img_url in enumerate(content.images, 1):
                    print(f"  {j}. {img_url[:80]}...")
            
            print(f"\n内容长度: {len(content.content)} 字符")
            print(f"\n内容预览:")
            print("-" * 60)
            preview = content.content[:500]
            print(preview)
            if len(content.content) > 500:
                print("...")
            print("-" * 60)
            
            print(f"\n统计:")
            print(f"  点赞: {content.stats.get('likes', 0)}")
            print(f"  评论: {content.stats.get('comments', 0)}")
            print(f"  收藏: {content.stats.get('collects', 0)}")
        
        # 获取OCR指标
        if service.ocr_processor:
            metrics = service.ocr_processor.get_metrics()
            print(f"\n{'='*60}")
            print("OCR 处理统计")
            print(f"{'='*60}")
            print(f"处理图片数: {metrics['images_processed']}")
            print(f"缓存命中数: {metrics['images_cached']}")
            print(f"失败数: {metrics['images_failed']}")
            print(f"缓存命中率: {metrics['cache_hit_rate']:.1%}")
            print(f"平均处理时间: {metrics['avg_processing_time']:.2f}秒")
        
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 关闭服务
        await service.close()
    
    print(f"\n{'='*80}")
    print("测试完成")
    print(f"{'='*80}")


if __name__ == "__main__":
    asyncio.run(test_enhanced_crawler())
