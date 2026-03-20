"""
添加 external_links 列到 policy_documents 表
"""

import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.config import settings

def add_external_links_column():
    """添加 external_links 列"""
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        try:
            # 检查列是否已存在
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'policy_documents' AND column_name = 'external_links'
            """))
            
            if result.fetchone() is None:
                print("添加 external_links 列...")
                conn.execute(text("ALTER TABLE policy_documents ADD COLUMN external_links JSON"))
                conn.commit()
                print("external_links 列添加成功")
            else:
                print("external_links 列已存在")
            
            # 验证
            result = conn.execute(text("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'policy_documents'
                ORDER BY ordinal_position
            """))
            columns = result.fetchall()
            print("\n当前表结构:")
            for col in columns:
                print(f"  {col[0]}: {col[1]}")
                
        except Exception as e:
            print(f"错误: {e}")
            conn.rollback()

if __name__ == "__main__":
    add_external_links_column()
