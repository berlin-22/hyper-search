"""
Unified scoring module for hyper-search.

All scoring logic lives here. Other modules import these functions
instead of implementing their own formulas.
"""

import math
import sqlite3
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.config import (
    EMBEDDING_MODEL,
    RELEVANCE_WEIGHT, POPULARITY_WEIGHT,
    RATING_WEIGHT, POPULARITY_NORM_WEIGHT,
    SEMANTIC_WEIGHT, QUALITY_WEIGHT,
    DB_PATH,
)

# Lazy-loaded model (shared across calls)
_model = None


def get_model():
    """Load the sentence-transformer model once and cache it."""
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


# ---------- HELPERS ----------

def infer_language(text: str) -> str:
    """Guess language from title keywords."""
    t = text.lower()
    if any(x in t for x in ["tamil", "தமிழ்"]):
        return "tamil"
    if any(x in t for x in ["hindi", "हिंदी"]):
        return "hindi"
    return "english"


def infer_difficulty(title: str, duration: int | None = None) -> str:
    """Guess difficulty level from title and optional duration (minutes)."""
    t = title.lower()
    if any(x in t for x in ["advanced", "deep", "expert"]):
        return "advanced"
    if any(x in t for x in ["intermediate", "project"]):
        return "intermediate"
    if duration and duration > 360:
        return "advanced"
    if duration and duration > 120:
        return "intermediate"
    return "beginner"


# ---------- LIVE SCORING (YouTube API results) ----------

def score_live_result(query: str, title: str, views: int) -> float:
    """
    Score a single live result (e.g. YouTube).
    Blends semantic relevance with log-scaled popularity.
    """
    model = get_model()
    relevance = float(cosine_similarity(
        model.encode([query]),
        model.encode([title])
    )[0][0])
    popularity = math.log(views + 1)
    return round(RELEVANCE_WEIGHT * relevance + POPULARITY_WEIGHT * popularity, 3)


# ---------- DB SCORING (batch normalization) ----------

def normalize_and_score_db():
    """
    Batch job: read all courses from DB, normalize rating & popularity,
    compute final_score, and write back.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT course_id, rating, reviews_count, views FROM courses")
    rows = cursor.fetchall()

    ratings = [r[1] for r in rows if r[1] is not None]
    popularities = [(r[2] or 0) + (r[3] or 0) for r in rows]

    max_rating = max(ratings) if ratings else 1
    max_popularity = max(popularities) if popularities else 1

    for (course_id, rating, reviews, views), popularity in zip(rows, popularities):
        norm_rating = (rating / max_rating) if rating else 0
        norm_popularity = popularity / max_popularity

        final_score = RATING_WEIGHT * norm_rating + POPULARITY_NORM_WEIGHT * norm_popularity

        cursor.execute("""
            UPDATE courses
            SET norm_rating=?, norm_popularity=?, final_score=?
            WHERE course_id=?
        """, (round(norm_rating, 3), round(norm_popularity, 3), round(final_score, 3), course_id))

    conn.commit()
    conn.close()
    return len(rows)


# ---------- SEMANTIC RERANKING ----------

def semantic_rerank(query: str, courses: list[dict]) -> list[dict]:
    """
    Rerank a list of course dicts by semantic similarity to the query.
    Each dict must have 'title', 'description' (optional), and 'final_score'.
    Returns a new list sorted by combined score, descending.
    """
    if not courses:
        return []

    model = get_model()
    texts = [f"{c['title']}. {c.get('description', '')} {c.get('platform', '')}" for c in courses]

    query_emb = model.encode([query])
    course_embs = model.encode(texts)
    similarities = cosine_similarity(query_emb, course_embs)[0]

    results = []
    for course, sim in zip(courses, similarities):
        quality = course.get("final_score", 0) or 0
        combined = round(SEMANTIC_WEIGHT * float(sim) + QUALITY_WEIGHT * quality, 3)
        results.append({**course, "final_score": combined})

    results.sort(key=lambda x: x["final_score"], reverse=True)
    return results
