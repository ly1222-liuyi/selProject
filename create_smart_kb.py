"""
创建智能默认知识库
"""
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/campus_knowledge')
engine = create_engine(db_url)

with engine.connect() as conn:
    # 检查是否已存在
    result = conn.execute(text("""
        SELECT id FROM knowledge_bases WHERE id = 'smart_default'
    """))
    existing = result.fetchone()
    
    if existing:
        print("智能默认知识库已存在")
    else:
        # 创建智能默认知识库
        conn.execute(text("""
            INSERT INTO knowledge_bases (
                id, name, description, color, document_count, vector_count,
                segment_mode, segment_identifier, max_segment_length, overlap_length,
                remove_extra_spaces, remove_urls, use_qa_segment,
                index_mode, retrieval_mode, enable_rerank, top_k,
                enable_score_threshold, score_threshold, created_at, updated_at
            ) VALUES (
                'smart_default', '智能默认知识库', '智能提取正文内容，过滤导航、广告等无关信息',
                '#52c41a', 0, 0,
                'general', '\\n\\n', 500, 50,
                true, true, false,
                'quality', 'hybrid', true, 3,
                false, 0.5, NOW(), NOW()
            )
        """))
        conn.commit()
        print("✓ 创建智能默认知识库成功")
    
    # 检查默认知识库
    result = conn.execute(text("""
        SELECT id, name FROM knowledge_bases WHERE id = 'default'
    """))
    default_kb = result.fetchone()
    
    if default_kb:
        print(f"默认知识库已存在: {default_kb[1]}")
    else:
        # 创建默认知识库
        conn.execute(text("""
            INSERT INTO knowledge_bases (
                id, name, description, color, document_count, vector_count,
                segment_mode, segment_identifier, max_segment_length, overlap_length,
                remove_extra_spaces, remove_urls, use_qa_segment,
                index_mode, retrieval_mode, enable_rerank, top_k,
                enable_score_threshold, score_threshold, created_at, updated_at
            ) VALUES (
                'default', '默认知识库', '存储完整网页内容',
                '#4285f4', 0, 0,
                'general', '\\n\\n', 500, 50,
                true, true, false,
                'quality', 'hybrid', true, 3,
                false, 0.5, NOW(), NOW()
            )
        """))
        conn.commit()
        print("✓ 创建默认知识库成功")
    
    # 列出所有知识库
    result = conn.execute(text("SELECT id, name, description FROM knowledge_bases"))
    print("\n当前知识库列表:")
    for row in result:
        print(f"  - {row[0]}: {row[1]} ({row[2] or '无描述'})")
