"""
添加 knowledge_base_id 字段到 policy_documents 表
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def add_knowledge_base_id_column():
    """添加 knowledge_base_id 列"""
    # 获取数据库URL
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("错误: 未找到 DATABASE_URL 环境变量")
        return
    
    print(f"连接数据库...")
    engine = create_engine(database_url)
    
    with engine.connect() as conn:
        # 检查列是否已存在
        result = conn.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'policy_documents' 
            AND column_name = 'knowledge_base_id'
        """))
        
        if result.fetchone():
            print("knowledge_base_id 列已存在，跳过")
            return
        
        # 添加列
        print("正在添加 knowledge_base_id 列...")
        conn.execute(text("""
            ALTER TABLE policy_documents 
            ADD COLUMN knowledge_base_id VARCHAR(50) DEFAULT 'default' NOT NULL
        """))
        
        # 创建索引
        print("正在创建索引...")
        conn.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_policy_documents_knowledge_base_id 
            ON policy_documents (knowledge_base_id)
        """))
        
        conn.commit()
        print("完成！所有现有文档已设置为 'default' 知识库")

if __name__ == "__main__":
    add_knowledge_base_id_column()
