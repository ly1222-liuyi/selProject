"""add task_type and search_keywords fields

Revision ID: task_type_001
Revises: crawler_mgmt_001
Create Date: 2025-01-01

添加任务类型字段，支持URL检索和全网检索
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'task_type_001'
down_revision = 'crawler_mgmt_001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 添加 task_type 字段
    op.add_column('crawler_tasks', sa.Column('task_type', sa.String(20), nullable=True, server_default='url'))
    
    # 添加 search_keywords 字段
    op.add_column('crawler_tasks', sa.Column('search_keywords', sa.String(500), nullable=True))
    
    # 修改 target_url 为可空（全网检索时不需要）
    op.alter_column('crawler_tasks', 'target_url', nullable=True)


def downgrade() -> None:
    # 删除新字段
    op.drop_column('crawler_tasks', 'search_keywords')
    op.drop_column('crawler_tasks', 'task_type')
    
    # 恢复 target_url 为非空
    op.alter_column('crawler_tasks', 'target_url', nullable=False)
