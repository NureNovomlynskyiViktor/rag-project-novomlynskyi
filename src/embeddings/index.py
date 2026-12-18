"""Build and verify a persistent Chroma index from precomputed embeddings."""
import hashlib
import json

import numpy as np

from src.embeddings.encoder import read_chunks
from src.embeddings.representation import cache_path, settings_for


def load_inputs(root, with_title=False):
    cfg = json.loads((root / "config/settings.json").read_text(encoding="utf-8-sig"))
    path = root / cfg["paths"]["chunks"]
    store = settings_for(cfg, with_title)["vector_store"]
    if store["type"] != "chroma" or store["metric"] != "cosine":
        raise ValueError("Expected Chroma with cosine distance")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows = read_chunks(path)
    with np.load(cache_path(root, with_title), allow_pickle=False) as cache:
        mode = cache["representation"].item() if "representation" in cache else "text"
        if mode != ("title+text" if with_title else "text"):
            raise ValueError("Embedding representation mismatch")
        if cache["chunks_sha256"].item() != digest:
            raise ValueError("Corpus SHA256 mismatch")
        if cache["model"].item() != cfg["embeddings"]["model"]:
            raise ValueError("Embedding model mismatch")
        if cache["chunk_ids"].tolist() != [r["chunk_id"] for r in rows]:
            raise ValueError("Chunk ID order mismatch")
        vectors = cache["embeddings"]
    if vectors.shape != (len(rows), cfg["embeddings"]["dimension"]) or vectors.dtype != np.float32:
        raise ValueError("Invalid matrix shape or dtype")
    if not np.isfinite(vectors).all() or not np.allclose(
        np.linalg.norm(vectors, axis=1), 1, atol=1e-5, rtol=0
    ):
        raise ValueError("Invalid embedding values")
    return rows, vectors, store["collection"]


def metadata(row):
    return {key: value for key, value in row.items() if key not in ("chunk_id", "text")}


def build(client, name, rows, vectors):
    collection = client.create_collection(
        name=name, embedding_function=None, configuration={"hnsw": {"space": "cosine"}}
    )
    size = min(512, client.get_max_batch_size())
    for i in range(0, len(rows), size):
        batch = rows[i:i + size]
        collection.add(ids=[r["chunk_id"] for r in batch],
                       documents=[r["text"] for r in batch],
                       metadatas=[metadata(r) for r in batch],
                       embeddings=vectors[i:i + size].tolist())


def verify(client, name, rows, vectors):
    collection = client.get_collection(name=name, embedding_function=None)
    if collection.count() != len(rows):
        raise ValueError("Collection count mismatch")
    if collection.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("Distance metric mismatch")
    for i in range(0, len(rows), 256):
        batch = rows[i:i + 256]
        result = collection.get(ids=[r["chunk_id"] for r in batch],
                                include=["documents", "metadatas", "embeddings"])
        positions = {key: j for j, key in enumerate(result["ids"])}
        for offset, row in enumerate(batch):
            key = row["chunk_id"]
            j = positions.get(key)
            if (j is None or result["documents"][j] != row["text"]
                    or result["metadatas"][j] != metadata(row)
                    or not np.allclose(result["embeddings"][j], vectors[i + offset],
                                       atol=1e-6, rtol=1e-5)):
                raise ValueError(f"Stored record mismatch: {key}")
