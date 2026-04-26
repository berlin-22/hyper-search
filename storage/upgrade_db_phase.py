import sqlite3
import os

# ---------------- PATH ----------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

def add_column(column_sql):
    try:
        cursor.execute(column_sql)
        print("✅ Added:", column_sql.split()[2])
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower():
            print("ℹ️ Column already exists:", column_sql.split()[2])
        else:
            raise e

# ---------------- ADD COLUMNS ----------------
add_column("ALTER TABLE courses ADD COLUMN thumbnail_url TEXT")
add_column("ALTER TABLE courses ADD COLUMN views INTEGER")
add_column("ALTER TABLE courses ADD COLUMN likes INTEGER")
add_column("ALTER TABLE courses ADD COLUMN duration INTEGER")
add_column("ALTER TABLE courses ADD COLUMN language TEXT")
add_column("ALTER TABLE courses ADD COLUMN price_amount REAL")
add_column("ALTER TABLE courses ADD COLUMN currency TEXT")

conn.commit()
conn.close()

print("🎯 Database upgrade (Phase 9) completed")
