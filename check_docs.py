import os
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:password@localhost:5432/campus_knowledge')
engine = create_engine(db_url)
Session = sessionmaker(bind=engine)
db = Session()

# 查找 hbu.edu.cn 相关的文档
print("=== hbu.edu.cn 相关文档 ===")
result = db.execute(text("SELECT id, title, source_url FROM policy_documents WHERE source_url LIKE '%hbu.edu.cn%' ORDER BY source_url LIMIT 30"))
rows = result.fetchall()

for r in rows:
    title = (r[1][:50] + "...") if r[1] and len(r[1]) > 50 else (r[1] or "None")
    url = r[2] or "None"
    print(f"  {url}")
    print(f"    标题: {title}")
    print()

# 统计 hbu.edu.cn 文档数量
result = db.execute(text("SELECT COUNT(*) FROM policy_documents WHERE source_url LIKE '%hbu.edu.cn%'"))
count = result.fetchone()[0]
print(f"\nhbu.edu.cn 相关文档总数: {count}")

db.close()
