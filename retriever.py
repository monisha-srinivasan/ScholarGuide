import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SCHEMES = json.load(open("data/schemes.json", encoding="utf-8"))
_vec = TfidfVectorizer(stop_words="english")
_matrix = _vec.fit_transform([s["name"] + " " + s["text"] for s in SCHEMES])

def retrieve(query, k=3):
    scores = cosine_similarity(_vec.transform([query]), _matrix)[0]
    ranked = sorted(zip(scores, SCHEMES), key=lambda x: -x[0])
    return [s for score, s in ranked[:k]]