from sqlalchemy import create_engine, text
import os

DATABASE_URL = "postgresql://postgres:password@localhost:5432/campus_knowledge"

def check():
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            print("Checking for 'api_key' in system_config...")
            result = conn.execute(text("SELECT id, category, key, value FROM system_config WHERE key = 'api_key'"))
            rows = result.fetchall()
            if not rows:
                print("No 'api_key' found in system_config.")
            else:
                for row in rows:
                    print(f"Found: Category={row[1]}, Key={row[2]}, ValueLength={len(str(row[3]))}")
            
            print("\nChecking for 'provider' in system_config...")
            result = conn.execute(text("SELECT value FROM system_config WHERE category='vector' AND key='provider'"))
            row = result.fetchone()
            if row:
                print(f"Provider: {row[0]}")
            else:
                print("Provider not set.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check()
