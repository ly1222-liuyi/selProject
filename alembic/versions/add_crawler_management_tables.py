"""add crawler management tables

Revision ID: crawler_mgmt_001
Revises: d3dfc1e6e52a
Create Date: 2025-01-01

扩展爬虫任务表，添加爬取历史表和全局配置表
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'crawler_mgmt_001'
down_revision = 'd3dfc1e6e52a'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. 扩展 crawler_tasks 表，添加新字段
    op.add_column('crawler_tasks', sa.Column('crawl_mode', sa.String(20), nullable=True, server_default='recursive'))
    op.add_column('crawler_tasks', sa.Column('max_depth', sa.Integer(), nullable=True, server_default='3'))
    op.add_column('crawler_tasks', sa.Column('max_pages', sa.Integer(), nullable=True, server_default='50'))
    op.add_column('crawler_tasks', sa.Column('url_include_patterns', sa.JSON(), nullable=True, server_default='[]'))
    op.add_column('crawler_tasks', sa.Column('url_exclude_patterns', sa.JSON(), nullable=True, server_default='[]'))
    op.add_column('crawler_tasks', sa.Column('request_interval', sa.Integer(), nullable=True, server_default='1000'))
    op.add_column('crawler_tasks', sa.Column('concurrent_requests', sa.Integer(), nullable=True, server_default='1'))
    op.add_column('crawler_tasks', sa.Column('schedule_preset', sa.String(20), nullable=True))
    
    # 2. 创建 crawl_history 表
    op.create_table(
        'crawl_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('task_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('crawler_tasks.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='running'),
        sa.Column('pages_crawled', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('documents_created', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('documents_updated', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('errors_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('crawled_urls', sa.JSON(), nullable=False, server_default='[]'),
        sa.Column('error_logs', sa.JSON(), nullable=False, server_default='[]'),
        sa.Column('skipped_urls', sa.JSON(), nullable=False, server_default='[]'),
        sa.Column('config_snapshot', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
    )
    
    # 3. 创建 crawler_config 表
    op.create_table(
        'crawler_config',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('key', sa.String(100), nullable=False, unique=True, index=True),
        sa.Column('value', sa.JSON(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    # 删除 crawler_config 表
    op.drop_table('crawler_config')
    
    # 删除 crawl_history 表
    op.drop_table('crawl_history')
    
    # 删除 crawler_tasks 表的新字段
    op.drop_column('crawler_tasks', 'schedule_preset')
    op.drop_column('crawler_tasks', 'concurrent_requests')
    op.drop_column('crawler_tasks', 'request_interval')
    op.drop_column('crawler_tasks', 'url_exclude_patterns')
    op.drop_column('crawler_tasks', 'url_include_patterns')
    op.drop_column('crawler_tasks', 'max_pages')
    op.drop_column('crawler_tasks', 'max_depth')
    op.drop_column('crawler_tasks', 'crawl_mode')
