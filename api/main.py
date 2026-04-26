import sys
import os
import math
import sqlite3
import requests
from functools import lru_cache
from time import time

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# -- Path setup --
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from core.config import (
    YOUTUBE_API_KEY, DB_PATH, API_TITLE,
    DEFAULT_TOP_K, MAX_YOUTUBE_RESULTS,
    YOUTUBE_SEARCH_URL, YOUTUBE_VIDEOS_URL,
    RELEVANCE_WEIGHT, POPULARITY_WEIGHT,
)
from core.schema import CourseResult, LearningStep, SearchResponse, HealthResponse
from processor.scorer import get_model, infer_language, infer_difficulty, semantic_rerank

# ---------- APP ----------
app = FastAPI(title=API_TITLE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Warm up model at startup
model = get_model()

# ---------- CACHE ----------
_cache: dict[str, tuple[float, dict]] = {}
CACHE_TTL = 300  # seconds


def get_cached(key: str):
    """Return cached value if it exists and is fresh, else None."""
    if key in _cache:
        ts, data = _cache[key]
        if time() - ts < CACHE_TTL:
            return data
        del _cache[key]
    return None


def set_cache(key: str, data: dict):
    _cache[key] = (time(), data)


# ---------- HELPERS ----------
def build_learning_path(topic: str) -> list[dict]:
    return [
        {"level": "Beginner", "focus": f"Learn {topic} basics, syntax, and fundamentals", "outcome": "Strong foundation"},
        {"level": "Intermediate", "focus": f"Projects, problem solving, and applied {topic}", "outcome": "Build real projects"},
        {"level": "Advanced", "focus": f"Optimization, frameworks, and mastery in {topic}", "outcome": "Industry-ready skills"},
    ]


# ---------- YOUTUBE ----------
def fetch_youtube(query: str, max_results: int = MAX_YOUTUBE_RESULTS) -> list[dict]:
    """Fetch videos from YouTube Data API v3 with live semantic scoring."""
    if not YOUTUBE_API_KEY:
        return []

    try:
        r = requests.get(YOUTUBE_SEARCH_URL, params={
            "part": "snippet",
            "q": f"{query} full course",
            "type": "video",
            "videoDuration": "long",
            "maxResults": max_results,
            "regionCode": "IN",
            "key": YOUTUBE_API_KEY,
        }, timeout=10).json()
    except requests.RequestException:
        return []

    if "items" not in r:
        return []

    ids = [i["id"]["videoId"] for i in r["items"]]

    try:
        stats = requests.get(YOUTUBE_VIDEOS_URL, params={
            "part": "statistics,contentDetails",
            "id": ",".join(ids),
            "key": YOUTUBE_API_KEY,
        }, timeout=10).json()
    except requests.RequestException:
        stats = {"items": []}

    stats_map = {v["id"]: v for v in stats.get("items", [])}

    from sklearn.metrics.pairwise import cosine_similarity as cos_sim

    query_emb = model.encode([query])

    results = []
    for i in r["items"]:
        vid = i["id"]["videoId"]
        s = stats_map.get(vid, {}).get("statistics", {})
        title = i["snippet"]["title"]
        views = int(s.get("viewCount", 0))

        relevance = float(cos_sim(query_emb, model.encode([title]))[0][0])
        popularity = math.log(views + 1)
        score = round(RELEVANCE_WEIGHT * relevance + POPULARITY_WEIGHT * popularity, 3)

        results.append({
            "title": title,
            "platform": "youtube",
            "price": "free",
            "url": f"https://youtube.com/watch?v={vid}",
            "thumbnail": i["snippet"]["thumbnails"]["high"]["url"],
            "language": infer_language(title),
            "difficulty": infer_difficulty(title),
            "final_score": score,
        })

    return results


# ---------- DB SEARCH ----------
def search_db(query: str, platform: str) -> list[dict]:
    """Search courses from the local database for a given platform, reranked semantically."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT title, platform, url, thumbnail_url, language, level, price, final_score, description
            FROM courses
            WHERE platform = ?
        """, (platform,))
        rows = cursor.fetchall()
        conn.close()
    except sqlite3.Error:
        return []

    if not rows:
        return []

    courses = []
    for row in rows:
        courses.append({
            "title": row[0],
            "platform": row[1],
            "url": row[2],
            "thumbnail": row[3],
            "language": row[4] or infer_language(row[0]),
            "difficulty": row[5] or infer_difficulty(row[0]),
            "price": row[6] or "paid",
            "final_score": row[7] or 0.0,
            "description": row[8] or "",
        })

    # Semantically rerank against the user query
    return semantic_rerank(query, courses)


# ---------- ENDPOINTS ----------
@app.get("/search", response_model=SearchResponse)
def search(q: str = Query(..., min_length=1), top_k: int = DEFAULT_TOP_K):
    """Search for courses across all platforms."""
    cache_key = f"{q.lower().strip()}:{top_k}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    try:
        yt_results = sorted(fetch_youtube(q), key=lambda x: x["final_score"], reverse=True)[:top_k]
    except Exception:
        yt_results = []

    udemy_results = search_db(q, "udemy")[:top_k]
    coursera_results = search_db(q, "coursera")[:top_k]

    response = {
        "learning_path": build_learning_path(q),
        "youtube": yt_results,
        "udemy": udemy_results,
        "coursera": coursera_results,
    }

    set_cache(cache_key, response)
    return response


@app.get("/health", response_model=HealthResponse)
def health():
    """Health check endpoint."""
    db_ok = False
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("SELECT 1")
        conn.close()
        db_ok = True
    except sqlite3.Error:
        pass

    return {
        "status": "ok" if db_ok else "degraded",
        "db_connected": db_ok,
        "model_loaded": model is not None,
    }
