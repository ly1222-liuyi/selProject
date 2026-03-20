from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models.policy_document import PolicyDocument

engine = create_engine(settings.database_url)
Session = sessionmaker(bind=engine)
db = Session()

docs = db.query(PolicyDocument).filter(
    PolicyDocument.source_type == 'media_crawler'
).limit(3).all()

for d in docs:
    print(f"Title: {d.title}")
    content = d.content if d.content else "EMPTY"
    print(f"Content Length: {len(content)}")
    print(f"Content Preview: {content[:500]}")
    print("---")

db.close()
