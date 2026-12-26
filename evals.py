"""Retrieval eval: an LLM paraphrases indexed questions; measure hit@4. Needs an API key."""
import random
from app.config import settings
from app.llm import ask
from app.search import client, search

points = client().scroll(settings.collection, limit=2000)[0]
hits = total = 0
for p in random.Random(42).sample(points, 30):
    q = ask("Paraphrase this IT question using different words. Return only the question.", p.payload["question"])
    if q:
        total += 1
        hits += any(s["question"] == p.payload["question"] for s in search(q))
print(f"hit@4: {hits / total:.2f} on {total} questions" if total else "No LLM replies; check your API key")
