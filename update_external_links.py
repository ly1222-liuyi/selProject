"""
为现有文档补充外链信息
对于已经爬取但没有外链信息的文档，重新提取外链
"""

import os
import sys
import json
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings

def validate_url(url: str) -> bool:
    """验证URL格式"""
    try:
        result = urlparse(url)
        return all([
            result.scheme in ['http', 'https'],
            result.netloc,
            result.netloc.strip()
        ])
    except Exception:
        return False

def extract_links_from_content(content: str, source_url: str) -> list:
    """从内容中提取链接（如果内容是HTML）"""
    links = []
    seen = set()
    
    try:
        soup = BeautifulSoup(content, 'html.parser')
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(source_url, href)
            if validate_url(absolute_url) and absolute_url not in seen:
                seen.add(absolute_url)
                links.append(absolute_url)
    except:
        pass
    
    return links

def update_documents_with_links():
    """更新文档的外链信息"""
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        try:
            # 获取默认知识库中没有外链信息的文档
            result = conn.execute(text("""
                SELECT id, title, content, source_url 
                FROM policy_documents 
                WHERE knowledge_base_id = 'default' 
                AND source_type = 'crawler'
                AND external_links IS NULL
            """))
            docs = result.fetchall()
            
            print(f"找到 {len(docs)} 个需要更新外链的文档")
            
            updated = 0
            for doc in docs:
                doc_id, title, content, source_url = doc
                # 尝试从内容中提取链接
                links = extract_links_from_content(content, source_url)
                
                if links:
                    conn.execute(
                        text("UPDATE policy_documents SET external_links = :links WHERE id = :id"),
                        {"links": json.dumps(links), "id": doc_id}
                    )
                    updated += 1
                    print(f"  更新文档: {title[:50]}... ({len(links)} 个链接)")
            
            conn.commit()
            print(f"\n完成！更新了 {updated} 个文档")
            
        except Exception as e:
            print(f"错误: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    update_documents_with_links()
