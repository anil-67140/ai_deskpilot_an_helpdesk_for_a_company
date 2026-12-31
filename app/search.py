"""Hybrid search (dense + BM25, fused with RRF) followed by cross-encoder reranking."""
from functools import lru_cache
from qdrant_client import QdrantClient, models
from app.config import settings

DENSE, SPARSE = "BAAI/bge-small-en-v1.5", "Qdrant/bm25"

@lru_cache
def client():
    return QdrantClient(path=settings.qdrant_path)

@lru_cache
def reranker():
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    return TextCrossEncoder("Xenova/ms-marco-MiniLM-L-6-v2")

def search(query: str, k: int = 4, rerank: bool = True) -> list[dict]:
    hits = client().query_points(settings.collection, prefetch=[
        models.Prefetch(query=models.Document(text=query, model=DENSE), using="dense", limit=20),
        models.Prefetch(query=models.Document(text=query, model=SPARSE), using="sparse", limit=20),
    ], query=models.FusionQuery(fusion=models.Fusion.RRF), limit=20).points
    docs = [h.payload for h in hits]
    if not rerank:
        return docs[:k]
    scores = reranker().rerank(query, [f"{d['question']} {d['answer']}" for d in docs])
    ranked = sorted(zip(scores, docs), key=lambda pair: pair[0], reverse=True)
    return [{**d, "score": round(float(s), 3)} for s, d in ranked[:k]]
