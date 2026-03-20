"""add_source_type_to_policy_documents

Revision ID: d3dfc1e6e52a
Revises: 
Create Date: 2025-12-30 22:35:00.826774

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd3dfc1e6e52a'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 添加source_type列，默认值为'crawler'
    op.add_column('policy_documents', 
                  sa.Column('source_type', sa.String(20), nullable=False, 
                           server_default='crawler'))
    # 创建索引
    op.create_index('ix_policy_documents_source_type', 'policy_documents', ['source_type'])


def downgrade() -> None:
    """Downgrade schema."""
    # 删除索引
    op.drop_index('ix_policy_documents_source_type', 'policy_documents')
    # 删除列
    op.drop_column('policy_documents', 'source_type')
