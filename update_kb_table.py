"""
更新知识库表结构，添加新的设置字段
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text, inspect
from app.config import settings

def update_knowledge_base_table():
    """更新知识库表，添加新字段"""
    
    # 创建数据库连接
    engine = create_engine(settings.database_url)
    
    with engine.connect() as conn:
        # 检查表是否存在
        inspector = inspect(engine)
        if 'knowledge_bases' not in inspector.get_table_names():
            print("knowledge_bases 表不存在，将在首次运行时自动创建")
            return
        
        # 获取现有列
        existing_columns = [col['name'] for col in inspector.get_columns('knowledge_bases')]
        print(f"现有列: {existing_columns}")
        
        # 需要添加的列
        columns_to_add = [
            ("segment_mode", "VARCHAR(20) DEFAULT 'general'"),
            ("segment_identifier", "VARCHAR(20) DEFAULT '\\n\\n'"),
            ("max_segment_length", "INTEGER DEFAULT 500"),
            ("overlap_length", "INTEGER DEFAULT 50"),
            ("parent_chunk_type", "VARCHAR(20) DEFAULT 'paragraph'"),
            ("parent_segment_identifier", "VARCHAR(20)"),
            ("parent_max_length", "INTEGER"),
            ("child_segment_identifier", "VARCHAR(20)"),
            ("child_max_length", "INTEGER"),
            ("remove_extra_spaces", "BOOLEAN DEFAULT TRUE"),
            ("remove_urls", "BOOLEAN DEFAULT TRUE"),
            ("use_qa_segment", "BOOLEAN DEFAULT FALSE"),
            ("qa_language", "VARCHAR(20)"),
            ("index_mode", "VARCHAR(20) DEFAULT 'quality'"),
            ("embedding_model", "VARCHAR(100)"),
            ("retrieval_mode", "VARCHAR(20) DEFAULT 'vector'"),
            ("enable_rerank", "BOOLEAN DEFAULT TRUE"),
            ("rerank_model", "VARCHAR(100)"),
            ("top_k", "INTEGER DEFAULT 3"),
            ("enable_score_threshold", "BOOLEAN DEFAULT FALSE"),
            ("score_threshold", "FLOAT DEFAULT 0.5"),
            ("hybrid_mode", "VARCHAR(20)"),
            ("semantic_weight", "FLOAT"),
        ]
        
        # 添加缺失的列
        for col_name, col_type in columns_to_add:
            if col_name not in existing_columns:
                try:
                    sql = f"ALTER TABLE knowledge_bases ADD COLUMN {col_name} {col_type}"
                    conn.execute(text(sql))
                    conn.commit()
                    print(f"✓ 添加列: {col_name}")
                except Exception as e:
                    print(f"✗ 添加列 {col_name} 失败: {e}")
            else:
                print(f"- 列已存在: {col_name}")
        
        print("\n数据库表更新完成!")

if __name__ == "__main__":
    update_knowledge_base_table()
