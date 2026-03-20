from app.database import init_engine
from sqlalchemy import inspect

engine = init_engine()
inspector = inspect(engine)

columns = inspector.get_columns('policy_documents')
print("Columns in policy_documents table:")
for col in columns:
    print(f"  - {col['name']}: {col['type']}")

print("\nHas source_type:", any(c['name'] == 'source_type' for c in columns))
