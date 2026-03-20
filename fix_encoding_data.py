"""
修复编码问题的数据
删除乱码文档，保留正常的中文文档
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.policy_document import PolicyDocument
import re

def is_garbled(text: str) -> bool:
    """
    检查文本是否为乱码
    乱码特征：包含大量非常见字符、控制字符等
    """
    if not text:
        return False
    
    # 检查是否包含大量非ASCII且非中文的字符
    non_ascii_count = 0
    chinese_count = 0
    total_chars = len(text)
    
    for char in text:
        if ord(char) > 127:
            non_ascii_count += 1
            # 中文字符范围
            if '\u4e00' <= char <= '\u9fff':
                chinese_count += 1
    
    # 如果非ASCII字符很多，但中文字符很少，可能是乱码
    if non_ascii_count > total_chars * 0.3 and chinese_count < non_ascii_count * 0.3:
        return True
    
    # 检查是否包含大量特殊Unicode字符（通常是乱码）
    special_chars = sum(1 for char in text if ord(char) > 0x10000)
    if special_chars > total_chars * 0.1:
        return True
    
    return False

def clean_garbled_documents():
    """清理乱码文档"""
    print("=" * 60)
    print("清理乱码文档")
    print("=" * 60)
    
    # 创建数据库连接
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args={"client_encoding": "utf8"} if 'postgresql' in settings.database_url.lower() else {}
    )
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 查询所有文档
        docs = db.query(PolicyDocument).all()
        
        print(f"\n总共 {len(docs)} 条文档\n")
        
        garbled_docs = []
        normal_docs = []
        
        for doc in docs:
            if is_garbled(doc.title) or is_garbled(doc.content or ""):
                garbled_docs.append(doc)
                print(f"❌ 乱码文档: {doc.id}")
                print(f"   标题: {doc.title[:50]}...")
                print(f"   URL: {doc.source_url}")
                print()
            else:
                normal_docs.append(doc)
                print(f"✅ 正常文档: {doc.id}")
                print(f"   标题: {doc.title[:50] if len(doc.title) > 50 else doc.title}")
                print(f"   URL: {doc.source_url}")
                print()
        
        print(f"\n统计:")
        print(f"  正常文档: {len(normal_docs)} 条")
        print(f"  乱码文档: {len(garbled_docs)} 条")
        
        if garbled_docs:
            print(f"\n是否删除 {len(garbled_docs)} 条乱码文档? (y/n): ", end="")
            choice = input().strip().lower()
            
            if choice == 'y':
                for doc in garbled_docs:
                    db.delete(doc)
                db.commit()
                print(f"\n✅ 已删除 {len(garbled_docs)} 条乱码文档")
            else:
                print("\n❌ 取消删除操作")
        else:
            print("\n✅ 没有发现乱码文档")
        
    except Exception as e:
        print(f"错误: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    clean_garbled_documents()
