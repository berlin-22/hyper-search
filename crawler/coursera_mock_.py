import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

COURSERA_COURSES = [
    ("Python for Everybody", 4.8, 260000, "https://www.coursera.org/specializations/python"),
    ("Machine Learning with Python", 4.7, 180000, "https://www.coursera.org/learn/machine-learning-with-python"),
    ("Applied Data Science with Python", 4.6, 140000, "https://www.coursera.org/specializations/data-science-python"),
    ("Introduction to Python Programming", 4.5, 120000, "https://www.coursera.org/learn/python-programming"),
    ("AI Programming with Python", 4.7, 95000, "https://www.coursera.org/professional-certificates/ai-programming-python")
]

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

for title, rating, reviews, url in COURSERA_COURSES:
    cursor.execute("""
    INSERT OR IGNORE INTO courses
    (title, platform, url, instructor, description,
     rating, reviews_count, views, duration,
     level, price, last_updated)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        "coursera",
        url,
        "unknown",
        None,
        rating,
        reviews,
        None,
        None,
        "unknown",
        "paid",
        "unknown"
    ))
    print("Inserted:", title)

conn.commit()
conn.close()
