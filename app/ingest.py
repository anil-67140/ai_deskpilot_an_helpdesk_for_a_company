"""Download the Hugging Face dataset and index it in Qdrant. Run once."""
import json
from huggingface_hub import hf_hub_download
from qdrant_client import models
from app.config import settings
from app.search import DENSE, SPARSE, client

def main(limit: int = 2000):
    path = hf_hub_download("benjaminmacklin/IT_Support", "B_troubleshooting.jsonl", repo_type="dataset")
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    docs = list({r["instruction"]: {"question": r["instruction"], "answer": r["output"]}
                 for r in rows if r.get("instruction") and r.get("output")}.values())[:limit]
    db = client()
    if db.collection_exists(settings.collection):
        db.delete_collection(settings.collection)
    db.create_collection(settings.collection,
        vectors_config={"dense": models.VectorParams(size=384, distance=models.Distance.COSINE)},
        sparse_vectors_config={"sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)})
    db.upload_points(settings.collection, batch_size=64, points=[
        models.PointStruct(id=i, payload=d, vector={
            "dense": models.Document(text=d["question"], model=DENSE),
            "sparse": models.Document(text=d["question"], model=SPARSE)})
        for i, d in enumerate(docs)])
    print(f"Indexed {len(docs)} guides")
    db.close()

if __name__ == "__main__":
    main()
