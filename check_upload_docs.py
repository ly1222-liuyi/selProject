from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
load_dotenv()

db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/campus_kb')
engine = create_engine(db_url)
with engine.connect() as conn:
    result = conn.execute(text("SELECT id, knowledge_base_id, title, source_url, source_type FROM policy_documents WHERE source_type = 'upload' LIMIT 5"))
    for row in result:
        print(f'ID: {row[0]}, KB: {row[1]}, Title: {row[2]}, URL: {row[3]}')
