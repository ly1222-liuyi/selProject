"""
创建system_config表的脚本
"""
import sys
sys.path.insert(0, '.')

from app.database import engine
from app.models.system_config import SystemConfig

# 创建表
SystemConfig.__table__.create(engine, checkfirst=True)
print('system_config表创建成功')
