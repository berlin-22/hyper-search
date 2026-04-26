import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
INSERT OR IGNORE INTO courses
(title, platform, url, instructor, description, rating, reviews_count, views, duration, level, price, last_updated)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    "java for Beginners",
    "youtube",
    "https://youtube.com/dummy",
    "Test Channel",
    "Introductory Python course",
    4.6,
    1200,
    500000,
    180,
    "beginner",
    "free",
    "2024"
))

conn.commit()

cursor.execute("SELECT * FROM courses")
print(cursor.fetchall())

conn.close()
