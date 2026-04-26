import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")


def get_connection():
    """Return a new SQLite connection to the courses database."""
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the courses table with all columns if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        course_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        title           TEXT,
        platform        TEXT,
        url             TEXT UNIQUE,
        instructor      TEXT,
        description     TEXT,
        rating          REAL,
        reviews_count   INTEGER,
        views           INTEGER,
        likes           INTEGER,
        duration        INTEGER,
        level           TEXT,
        price           TEXT,
        price_amount    REAL,
        currency        TEXT,
        language        TEXT,
        thumbnail_url   TEXT,
        last_updated    TEXT,
        norm_rating     REAL,
        norm_popularity REAL,
        final_score     REAL
    )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized at:", DB_PATH)
