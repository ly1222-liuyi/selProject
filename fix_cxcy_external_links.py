"""
为 cxcy.hbu.edu.cn 文档补充外链信息
通过重新请求页面来提取链接
"""
import os
import sys
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings

def validate_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme in ['http', 'https'], result.netloc, result.netloc.strip()])
    except:
        return False

def extract_links_from_url(url: str) -> list:
    """从URL获取页面并提取链接"""
    links = []
    seen = set()
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = response.apparent_encoding or 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(url, href)
            if validate_url(absolute_url) and absolute_url not in seen:
                seen.add(absolute_url)
                links.append(absolute_url)
    except Exception as e:
        print(f"  获取页面失败: {e}")
    
    return links

def main():
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        # 获取 cxcy 文档
        result = conn.execute(text("""
            SELECT id, title, source_url 
            FROM policy_documents 
            WHERE source_url LIKE '%cxcy.hbu.edu.cn%'
            AND knowledge_base_id = 'default'
            AND (external_links IS NULL OR external_links::text = '[]' OR external_links::text = 'null')
            ORDER BY crawl_date DESC
        """))
        docs = result.fetchall()
        
        print(f"找到 {len(docs)} 个需要补充外链的文档")
        
        updated = 0
        for doc_id, title, source_url in docs:
            print(f"\n处理: {title[:40]}...")
            print(f"  URL: {source_url}")
            
            links = extract_links_from_url(source_url)
            
            if links:
                conn.execute(
                    text("UPDATE policy_documents SET external_links = :links WHERE id = :id"),
                    {"links": json.dumps(links), "id": doc_id}
                )
                updated += 1
                print(f"  提取到 {len(links)} 个链接")
            else:
                print(f"  未提取到链接")
        
        conn.commit()
        print(f"\n完成！更新了 {updated} 个文档")

if __name__ == "__main__":
    main()
