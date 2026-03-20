import os
import sys
from sqlalchemy import create_engine, text
import json

# Database URL from config (hardcoded for diagnosis)
DATABASE_URL = "postgresql://postgres:password@localhost:5432/campus_knowledge"

def check_vector_config():
    print("\n=== Vector Configuration (SystemConfig) ===")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT key, value FROM system_config WHERE category = 'vector'"))
            rows = result.fetchall()
            if not rows:
                print("No vector configuration found in system_config table!")
            for row in rows:
                key, value = row
                # Mask API key
                # value is likely a JSON string or dict depending on DB. 
                # SQLAlchemy with JSON type usually returns dict/list/primitive in Python.
                val_str = str(value)
                if 'api_key' in key and val_str:
                     val_str = "***"
                print(f"{key}: {val_str}")
    except Exception as e:
        print(f"Error checking config: {e}")

def check_document_status():
    print("\n=== Document Status Counts ===")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT status, count(*) FROM policy_documents GROUP BY status"))
            for row in result:
                print(f"Status '{row[0]}': {row[1]}")
            
            print("\n=== Sample Failed Documents (id, title, status) ===")
            # Check for non-active/success statuses
            result = conn.execute(text("SELECT id, title, status FROM policy_documents WHERE status != 'active' LIMIT 5"))
            for row in result:
                print(f"Doc: {row[1]} (ID: {row[0]}), Status: {row[2]}")
                
    except Exception as e:
        print(f"Error checking documents: {e}")

def check_logs():
    print("\n=== Recent Error Logs ===")
    log_file = "logs/app.log"
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            
            # Filter for meaningful errors (skip some noisy ones if needed)
            errors = [line for line in lines if "ERROR" in line]
            print(f"Total Error Lines: {len(errors)}")
            print("Last 15 Errors:")
            for line in errors[-15:]:
                print(line.strip())
        except Exception as e:
            print(f"Error reading logs: {e}")
    else:
        print("Log file not found.")

if __name__ == "__main__":
    check_vector_config()
    check_document_status()
    check_logs()
