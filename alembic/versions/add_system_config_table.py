"""add system_config table

Revision ID: add_system_config
Revises: add_task_type_field
Create Date: 2024-12-31

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_system_config'
down_revision: Union[str, None] = 'add_task_type_field'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 创建system_config表
    op.create_table(
        'system_config',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('key', sa.String(100), nullable=False),
        sa.Column('value', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # 创建索引
    op.create_index('ix_system_config_category', 'system_config', ['category'])
    op.create_index('ix_system_config_key', 'system_config', ['key'])


def downgrade() -> None:
    op.drop_index('ix_system_config_key', table_name='system_config')
    op.drop_index('ix_system_config_category', table_name='system_config')
    op.drop_table('system_config')
