"""
检查小红书文档中的图片信息
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import get_db
from app.models.policy_document import PolicyDocument
from sqlalchemy import desc

def check_xhs_images():
    """检查小红书文档的图片信息"""
    
    db = next(get_db())
    
    try:
        # 查询最近的小红书文档
        docs = db.query(PolicyDocument).filter(
            PolicyDocument.source_url.like('%xiaohongshu.com%')
        ).order_by(desc(PolicyDocument.publish_date)).limit(5).all()
        
        print(f'\n找到 {len(docs)} 个小红书文档\n')
        print('=' * 80)
        
        for i, doc in enumerate(docs, 1):
            print(f'\n文档 {i}:')
            print(f'  标题: {doc.title[:60]}')
            print(f'  URL: {doc.source_url}')
            print(f'  内容长度: {len(doc.content)} 字符')
            
            # 检查 extra_metadata 中的图片信息
            if doc.extra_metadata:
                print(f'  extra_metadata 类型: {type(doc.extra_metadata)}')
                print(f'  extra_metadata 内容: {doc.extra_metadata}')
                
                # 检查是否有 images 字段
                if isinstance(doc.extra_metadata, dict):
                    if 'images' in doc.extra_metadata:
                        images = doc.extra_metadata['images']
                        print(f'  ✅ 找到 images 字段: {len(images)} 张图片')
                        for j, img_url in enumerate(images[:3], 1):
                            print(f'    图片 {j}: {img_url[:80]}...')
                    else:
                        print(f'  ❌ extra_metadata 中没有 images 字段')
                        print(f'  可用字段: {list(doc.extra_metadata.keys())}')
            else:
                print(f'  ❌ extra_metadata 为空')
            
            # 检查内容中是否提到图片
            if '[本笔记包含' in doc.content:
                import re
                match = re.search(r'\[本笔记包含 (\d+) 张图片\]', doc.content)
                if match:
                    count = match.group(1)
                    print(f'  📝 内容中提到: {count} 张图片')
            
            print(f'\n  内容预览:')
            print(f'  {"-" * 76}')
            preview = doc.content[:300]
            for line in preview.split('\n'):
                print(f'  {line}')
            print(f'  {"-" * 76}')
            print()
        
    finally:
        db.close()

if __name__ == '__main__':
    check_xhs_images()
