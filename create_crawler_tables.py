"""创建爬虫管理相关的数据库表"""

from app.database import init_engine, Base
from app.models.crawler_task import CrawlerTask
from app.models.crawl_history import CrawlHistory
from app.models.crawler_config import CrawlerConfig

# 初始化引擎
engine = init_engine()

# 创建表
Base.metadata.create_all(bind=engine)

print("Tables created successfully!")
print("Created tables:")
for table in Base.metadata.tables:
    print(f"  - {table}")
