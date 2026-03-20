"""add knowledge base settings columns

Revision ID: add_kb_settings
Revises: 
Create Date: 2025-01-04

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_kb_settings'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """添加知识库设置字段"""
    # 检查表是否存在
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    
    if 'knowledge_bases' not in inspector.get_table_names():
        return
    
    # 获取现有列
    existing_columns = [col['name'] for col in inspector.get_columns('knowledge_bases')]
    
    # 分段设置
    if 'segment_mode' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('segment_mode', sa.String(20), nullable=True, server_default='general'))
    if 'segment_identifier' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('segment_identifier', sa.String(20), nullable=True, server_default='\\n\\n'))
    if 'max_segment_length' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('max_segment_length', sa.Integer(), nullable=True, server_default='500'))
    if 'overlap_length' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('overlap_length', sa.Integer(), nullable=True, server_default='50'))
    
    # 父子分段设置
    if 'parent_chunk_type' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('parent_chunk_type', sa.String(20), nullable=True, server_default='paragraph'))
    if 'parent_segment_identifier' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('parent_segment_identifier', sa.String(20), nullable=True))
    if 'parent_max_length' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('parent_max_length', sa.Integer(), nullable=True))
    if 'child_segment_identifier' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('child_segment_identifier', sa.String(20), nullable=True))
    if 'child_max_length' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('child_max_length', sa.Integer(), nullable=True))
    
    # 文本预处理
    if 'remove_extra_spaces' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('remove_extra_spaces', sa.Boolean(), nullable=True, server_default='true'))
    if 'remove_urls' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('remove_urls', sa.Boolean(), nullable=True, server_default='true'))
    if 'use_qa_segment' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('use_qa_segment', sa.Boolean(), nullable=True, server_default='false'))
    if 'qa_language' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('qa_language', sa.String(20), nullable=True))
    
    # 索引方式
    if 'index_mode' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('index_mode', sa.String(20), nullable=True, server_default='quality'))
    if 'embedding_model' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('embedding_model', sa.String(100), nullable=True))
    
    # 检索设置
    if 'retrieval_mode' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('retrieval_mode', sa.String(20), nullable=True, server_default='vector'))
    if 'enable_rerank' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('enable_rerank', sa.Boolean(), nullable=True, server_default='true'))
    if 'rerank_model' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('rerank_model', sa.String(100), nullable=True))
    if 'top_k' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('top_k', sa.Integer(), nullable=True, server_default='3'))
    if 'enable_score_threshold' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('enable_score_threshold', sa.Boolean(), nullable=True, server_default='false'))
    if 'score_threshold' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('score_threshold', sa.Float(), nullable=True, server_default='0.5'))
    
    # 混合检索设置
    if 'hybrid_mode' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('hybrid_mode', sa.String(20), nullable=True))
    if 'semantic_weight' not in existing_columns:
        op.add_column('knowledge_bases', sa.Column('semantic_weight', sa.Float(), nullable=True))


def downgrade():
    """移除知识库设置字段"""
    columns_to_drop = [
        'segment_mode', 'segment_identifier', 'max_segment_length', 'overlap_length',
        'parent_chunk_type', 'parent_segment_identifier', 'parent_max_length',
        'child_segment_identifier', 'child_max_length',
        'remove_extra_spaces', 'remove_urls', 'use_qa_segment', 'qa_language',
        'index_mode', 'embedding_model',
        'retrieval_mode', 'enable_rerank', 'rerank_model', 'top_k',
        'enable_score_threshold', 'score_threshold',
        'hybrid_mode', 'semantic_weight'
    ]
    
    for col in columns_to_drop:
        try:
            op.drop_column('knowledge_bases', col)
        except:
            pass
