import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT title, platform, rating, reviews_count
FROM courses
WHERE platform='coursera'
""")

for row in cursor.fetchall():
    print(row)

conn.close()
