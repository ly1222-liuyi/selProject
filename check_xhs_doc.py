import sys
import os
sys.path.append(os.getcwd())

import sqlite3

conn = sqlite3.connect('data/hbu_knowledge.db')
cursor = conn.cursor()

cursor.execute("SELECT title, content, source_url FROM policy_documents WHERE source_url LIKE '%xiaohongshu%' LIMIT 1")
row = cursor.fetchone()

if row:
    print("=== Title ===")
    print(row[0])
    print("\n=== Source URL ===")
    print(row[2])
    print("\n=== Content (first 3000 chars) ===")
    print(row[1][:3000] if row[1] else "None")
else:
    print("No XHS documents found in database.")

conn.close()
