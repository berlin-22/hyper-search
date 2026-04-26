import sqlite3
import os
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# ---- DB Path ----
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "courses.db")

# ---- Load Model ----
model = SentenceTransformer("all-MiniLM-L6-v2")

# ---- User Query ----
USER_QUERY = "python for beginners"

# ---- Fetch Courses ----
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
SELECT course_id, title, description, platform, final_score
FROM courses
WHERE final_score IS NOT NULL
""")

courses = cursor.fetchall()
conn.close()

# ---- Prepare Texts ----
course_texts = []
course_ids = []
quality_scores = []

for cid, title, desc, platform, final_score in courses:
    text = f"{title}. {desc or ''} {platform}"
    course_texts.append(text)
    course_ids.append(cid)
    quality_scores.append(final_score)

# ---- Embeddings ----
query_embedding = model.encode([USER_QUERY])
course_embeddings = model.encode(course_texts)

# ---- Similarity ----
similarities = cosine_similarity(query_embedding, course_embeddings)[0]

# ---- Final Score (Semantic × Quality) ----
final_results = []

for cid, sim, quality in zip(course_ids, similarities, quality_scores):
    combined_score = round((0.6 * sim) + (0.4 * quality), 3)
    final_results.append((cid, sim, quality, combined_score))

# ---- Sort ----
final_results.sort(key=lambda x: x[3], reverse=True)

# ---- Print Results ----
print("\nTop Results:\n")
for r in final_results[:10]:
    print(f"CourseID={r[0]} | relevance={r[1]:.3f} | quality={r[2]:.3f} | FINAL={r[3]}")
