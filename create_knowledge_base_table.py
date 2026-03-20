"""
创建知识库表的迁移脚本
"""

from app.database import init_engine
from sqlalchemy import text

def create_knowledge_base_table():
    """创建 knowledge_bases 表"""
    engine = init_engine()
    
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS knowledge_bases (
        id VARCHAR(50) PRIMARY KEY,
        name VARCHAR(200) NOT NULL,
        description TEXT,
        color VARCHAR(20) NOT NULL DEFAULT '#4285f4',
        document_count INTEGER NOT NULL DEFAULT 0,
        vector_count INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    # 创建索引
    create_index_sql = """
    CREATE INDEX IF NOT EXISTS idx_knowledge_bases_name ON knowledge_bases(name);
    """
    
    with engine.connect() as conn:
        conn.execute(text(create_table_sql))
        conn.execute(text(create_index_sql))
        conn.commit()
        print("✅ knowledge_bases 表创建成功")
        
        # 检查是否有默认知识库
        result = conn.execute(text("SELECT COUNT(*) FROM knowledge_bases WHERE id = 'default'"))
        count = result.scalar()
        
        if count == 0:
            # 插入默认知识库
            insert_sql = """
            INSERT INTO knowledge_bases (id, name, description, color, document_count, vector_count, created_at, updated_at)
            VALUES ('default', '默认知识库', '系统默认知识库，存储所有爬取的文档', '#4285f4', 0, 0, NOW(), NOW())
            """
            conn.execute(text(insert_sql))
            conn.commit()
            print("✅ 默认知识库创建成功")
        else:
            print("ℹ️  默认知识库已存在")

if __name__ == "__main__":
    create_knowledge_base_table()
