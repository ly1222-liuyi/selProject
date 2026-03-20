"""
添加 sort_order 列到 knowledge_bases 表
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

def add_sort_order_column():
    """添加 sort_order 列"""
    db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/campus_knowledge')
    print(f"连接数据库: {db_url}")
    
    engine = create_engine(db_url)
    
    with engine.connect() as conn:
        try:
            # 检查列是否已存在
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name = 'knowledge_bases' AND column_name = 'sort_order'
            """))
            
            if result.fetchone():
                print("sort_order 列已存在")
                return True
            
            # 添加 sort_order 列
            conn.execute(text("ALTER TABLE knowledge_bases ADD COLUMN sort_order INTEGER DEFAULT 0"))
            conn.commit()
            print("成功添加 sort_order 列")
            
            # 根据创建时间设置初始排序顺序
            conn.execute(text("""
                UPDATE knowledge_bases 
                SET sort_order = subq.rn - 1
                FROM (
                    SELECT id, ROW_NUMBER() OVER (ORDER BY created_at) as rn
                    FROM knowledge_bases
                ) as subq
                WHERE knowledge_bases.id = subq.id
            """))
            conn.commit()
            print("已设置初始排序顺序")
            
            # 验证
            result = conn.execute(text("SELECT id, name, sort_order FROM knowledge_bases ORDER BY sort_order"))
            rows = result.fetchall()
            print("\n当前知识库排序:")
            for row in rows:
                print(f"  {row[0]}: {row[1]} (sort_order={row[2]})")
            
            return True
            
        except Exception as e:
            print(f"添加列失败: {e}")
            return False

if __name__ == "__main__":
    add_sort_order_column()
