import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

print("Reading DB from:", DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("SELECT title, platform, url FROM courses WHERE platform='youtube'")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()
