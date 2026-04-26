import requests
import sqlite3
import os

# ---- DB Path (ABSOLUTE) ----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}

def search_udemy(query, max_results=10):
    url = "https://www.udemy.com/api-2.0/search-courses/"
    params = {
        "search": query,
        "page": 1,
        "page_size": max_results,
        "language": "en"
    }

    response = requests.get(url, headers=HEADERS, params=params)

    if response.status_code != 200:
        print("❌ Udemy API failed:", response.status_code)
        return []

    data = response.json()
    courses = []

    for course in data.get("results", []):
        title = course.get("title")
        rating = course.get("avg_rating")
        reviews = course.get("num_reviews")
        url = "https://www.udemy.com" + course.get("url")

        courses.append((title, rating, reviews, url))

    return courses


def store_courses(courses):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for title, rating, reviews, url in courses:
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


if __name__ == "__main__":
    query = "python for beginners"
    courses = search_udemy(query)

    print(f"\nFound {len(courses)} Udemy courses\n")
    store_courses(courses)
