import os
import sqlite3
import requests
from dotenv import load_dotenv
import isodate

# ---------------- PATH & ENV ----------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

if not YOUTUBE_API_KEY:
    raise ValueError("❌ YOUTUBE_API_KEY not found in .env")

DB_PATH = os.path.join(BASE_DIR, "courses.db")

# ---------------- YOUTUBE API ----------------
SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEO_DETAILS_URL = "https://www.googleapis.com/youtube/v3/videos"

# ---------------- HELPERS ----------------
def iso_to_minutes(duration):
    try:
        return int(isodate.parse_duration(duration).total_seconds() // 60)
    except Exception:
        return None

def infer_language(title):
    t = title.lower()
    if any(w in t for w in ["hindi", "தமிழ்", "telugu", "తెలుగు"]):
        return "regional"
    return "english"

# ---------------- FETCH VIDEOS ----------------
def fetch_youtube_videos(query, max_results=10):
    search_params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "regionCode": "IN",
        "relevanceLanguage": "en",
        "safeSearch": "moderate",
        "videoDuration": "medium",
        "key": YOUTUBE_API_KEY
    }

    search_resp = requests.get(SEARCH_URL, params=search_params)
    search_data = search_resp.json()

    if "error" in search_data:
        print("❌ YouTube API Error:")
        print(search_data["error"])
        return []


    items = search_data.get("items", [])
    if not items:
        print("⚠️ No videos returned by YouTube API")
        return []

    video_ids = [item["id"]["videoId"] for item in items]

    details_params = {
        "part": "statistics,contentDetails",
        "id": ",".join(video_ids),
        "key": YOUTUBE_API_KEY
    }

    details_resp = requests.get(VIDEO_DETAILS_URL, params=details_params)
    details_data = details_resp.json()

    details_map = {v["id"]: v for v in details_data.get("items", [])}

    videos = []
    for item in items:
        vid = item["id"]["videoId"]
        snippet = item["snippet"]
        details = details_map.get(vid, {})

        stats = details.get("statistics", {})
        content = details.get("contentDetails", {})

        videos.append({
            "title": snippet["title"],
            "thumbnail": snippet["thumbnails"]["high"]["url"],
            "url": f"https://www.youtube.com/watch?v={vid}",
            "views": int(stats.get("viewCount", 0)),
            "likes": int(stats.get("likeCount", 0)),
            "duration": iso_to_minutes(content.get("duration")),
            "language": infer_language(snippet["title"])
        })

    return videos

# ---------------- SAVE TO DB ----------------
def save_to_db(videos):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    for v in videos:
        cursor.execute("""
        INSERT OR IGNORE INTO courses
        (title, platform, url, thumbnail_url, views, likes,
         duration, language, price, final_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            v["title"],
            "youtube",
            v["url"],
            v["thumbnail"],
            v["views"],
            v["likes"],
            v["duration"],
            v["language"],
            "free",
            0.0
        ))
        print("🎥 Saved:", v["title"])

    conn.commit()
    conn.close()

# ---------------- RUN ----------------
if __name__ == "__main__":
    query = "python for beginners"
    videos = fetch_youtube_videos(query, max_results=10)
    save_to_db(videos)
    print(f"✅ Inserted {len(videos)} YouTube videos")
