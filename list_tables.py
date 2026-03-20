import sqlite3

conn = sqlite3.connect('data/hbu_knowledge.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("Tables in database:")
for t in tables:
    print(f"  - {t[0]}")

conn.close()
