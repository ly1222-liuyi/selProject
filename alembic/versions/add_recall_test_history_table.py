"""add recall test history table

Revision ID: add_recall_history
Revises: 
Create Date: 2026-01-13

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_recall_history'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 创建召回测试历史记录表
    op.create_table(
        'recall_test_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('knowledge_base_id', sa.String(50), nullable=False, index=True),
        sa.Column('query_text', sa.Text(), nullable=False),
        sa.Column('retrieval_mode', sa.String(20), nullable=False, default='vector'),
        sa.Column('top_k', sa.Integer(), nullable=False, default=5),
        sa.Column('score_threshold', sa.Float(), nullable=False, default=0.0),
        sa.Column('result_count', sa.Integer(), nullable=False, default=0),
        sa.Column('elapsed_ms', sa.Float(), nullable=False, default=0.0),
        sa.Column('results', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('recall_test_history')
