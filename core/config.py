import os
from dotenv import load_dotenv

# ---- Paths ----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")
ENV_PATH = os.path.join(BASE_DIR, ".env")

# ---- Load environment ----
load_dotenv(ENV_PATH)
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# ---- Scoring weights ----
# YouTube live search scoring
RELEVANCE_WEIGHT = 0.7
POPULARITY_WEIGHT = 0.3

# DB-based scoring (normalize_and_score.py)
RATING_WEIGHT = 0.6
POPULARITY_NORM_WEIGHT = 0.4

# Semantic reranking
SEMANTIC_WEIGHT = 0.6
QUALITY_WEIGHT = 0.4

# ---- Sentence transformer model ----
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ---- API settings ----
API_TITLE = "Smart Course Search"
DEFAULT_TOP_K = 10
MAX_YOUTUBE_RESULTS = 12

# ---- YouTube API ----
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
