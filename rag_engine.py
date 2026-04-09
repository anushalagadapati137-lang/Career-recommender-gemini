import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

_embedder = None

def _get_embedder():
    global _embedder
    if _embedder is None:
        print("[RAG] Loading embedding model...")
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def embed_texts(texts: list) -> np.ndarray:
    emb = _get_embedder().encode(texts, show_progress_bar=False, normalize_embeddings=True)
    return np.array(emb, dtype=np.float32)


class JobVectorStore:
    def __init__(self, jobs: list):
        self.jobs = jobs
        texts = [f"{j['title']} at {j['company']}. {j['description']}" for j in jobs]
        embeddings = embed_texts(texts)
        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)
        print(f"[RAG] Index built: {len(jobs)} jobs")

    def search(self, query: str, top_k: int = 5) -> list:
        qvec = embed_texts([query])
        scores, indices = self.index.search(qvec, min(top_k, len(self.jobs)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                job = dict(self.jobs[idx])
                job["score"] = round(float(score), 4)
                results.append(job)
        return results


def build_resume_query(parsed: dict) -> str:
    skills = ", ".join(parsed.get("skills", []))
    exp = parsed.get("experience_years", 0)
    edu = ", ".join(parsed.get("education", []))
    parts = []
    if skills:
        parts.append(f"Skills: {skills}")
    if exp:
        parts.append(f"{exp} years experience")
    if edu:
        parts.append(f"Education: {edu}")
    return ". ".join(parts) or "entry level data science candidate"
