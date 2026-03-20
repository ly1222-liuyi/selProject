"""
创建召回测试历史记录表
"""
from sqlalchemy import create_engine, text
from app.config import settings

def create_table():
    """创建召回测试历史记录表"""
    engine = create_engine(settings.database_url)
    
    create_sql = """
    CREATE TABLE IF NOT EXISTS recall_test_history (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        knowledge_base_id VARCHAR(50) NOT NULL,
        query_text TEXT NOT NULL,
        retrieval_mode VARCHAR(20) NOT NULL DEFAULT 'vector',
        top_k INTEGER NOT NULL DEFAULT 5,
        score_threshold FLOAT NOT NULL DEFAULT 0.0,
        result_count INTEGER NOT NULL DEFAULT 0,
        elapsed_ms FLOAT NOT NULL DEFAULT 0.0,
        results JSONB,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
    
    CREATE INDEX IF NOT EXISTS idx_recall_history_kb_id ON recall_test_history(knowledge_base_id);
    CREATE INDEX IF NOT EXISTS idx_recall_history_created_at ON recall_test_history(created_at DESC);
    """
    
    with engine.connect() as conn:
        conn.execute(text(create_sql))
        conn.commit()
        print("召回测试历史记录表创建成功！")

if __name__ == "__main__":
    create_table()
