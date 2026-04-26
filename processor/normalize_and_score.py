import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT course_id, rating, reviews_count, views
FROM courses
""")

rows = cursor.fetchall()

ratings = [r[1] for r in rows if r[1] is not None]
popularities = [
    (r[2] or 0) + (r[3] or 0)
    for r in rows
]

max_rating = max(ratings) if ratings else 1
max_popularity = max(popularities) if popularities else 1

for (course_id, rating, reviews, views), popularity in zip(rows, popularities):
    norm_rating = (rating / max_rating) if rating else 0
    norm_popularity = popularity / max_popularity

    final_score = (
        0.6 * norm_rating +
        0.4 * norm_popularity
    )

    cursor.execute("""
    UPDATE courses
    SET norm_rating=?, norm_popularity=?, final_score=?
    WHERE course_id=?
    """, (
        round(norm_rating, 3),
        round(norm_popularity, 3),
        round(final_score, 3),
        course_id
    ))

conn.commit()
conn.close()

print(f"Normalized & scored {len(rows)} courses")
