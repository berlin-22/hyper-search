import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

MOCK_UDEMY_COURSES = [
    ("Complete Python Bootcamp From Zero to Hero", 4.6, 480000, "https://www.udemy.com/course/python-bootcamp/"),
    ("100 Days of Code: The Complete Python Pro Bootcamp", 4.7, 320000, "https://www.udemy.com/course/100-days-of-code/"),
    ("Python for Beginners - Learn Programming from Scratch", 4.5, 210000, "https://www.udemy.com/course/python-for-beginners/"),
    ("Learn Python Programming Masterclass", 4.4, 95000, "https://www.udemy.com/course/python-programming-masterclass/"),
    ("The Modern Python 3 Bootcamp", 4.6, 87000, "https://www.udemy.com/course/the-modern-python-bootcamp/")
]

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

for title, rating, reviews, url in MOCK_UDEMY_COURSES:
    cursor.execute("""
    INSERT OR IGNORE INTO courses
    (title, platform, url, instructor, description,
     rating, reviews_count, views, duration,
     level, price, last_updated)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        "udemy",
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
