from sqlalchemy import create_engine, text
import json
DATABASE_URL = "postgresql://postgres:password@localhost:5432/campus_knowledge"

def check():
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        print("Checking system_config values (repr)...")
        result = conn.execute(text("SELECT key, value FROM system_config WHERE category='vector'"))
        for row in result:
            k, v = row
            # If value is a string in JSON, it comes out as string.
            print(f"Key: {k}, Value Repr: {repr(v)}")

if __name__ == "__main__":
    check()
