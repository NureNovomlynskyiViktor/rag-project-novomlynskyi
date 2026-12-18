"""Dense retrieval from the existing Witcher Codex collection."""
import math

from src.embeddings.encoder import encode_texts, load_model


def open_index(root, settings):
    path = root / settings["paths"]["vector_index"]
    if not (path / "chroma.sqlite3").is_file():
        raise FileNotFoundError(f"Missing index: {path}. Run python -m scripts.build_index")
    import chromadb
    client = chromadb.PersistentClient(path=str(path))
    store = settings["vector_store"]
    collection = client.get_collection(name=store["collection"], embedding_function=None)
    if store["metric"] != "cosine" or collection.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("Expected a cosine HNSW index")
    return collection


def retrieve(collection, vector, top_k):
    if top_k <= 0 or top_k > collection.count():
        raise ValueError("top_k must be between 1 and the collection size")
    response = collection.query(query_embeddings=[vector.tolist()], n_results=top_k,
                                include=["documents", "metadatas", "distances"])
    hits = []
    for key, text, meta, distance in zip(
        *(response[field][0] for field in ("ids", "documents", "metadatas", "distances")),
        strict=True
    ):
        if not math.isfinite(distance):
            raise ValueError(f"Invalid distance for {key}")
        hits.append({"chunk_id": key, "text": text, "metadata": meta,
                     "similarity": max(-1.0, min(1.0, 1.0 - distance))})
    if len({h["chunk_id"] for h in hits}) != top_k:
        raise ValueError("Incomplete or duplicate search results")
    return sorted(hits, key=lambda h: -h["similarity"])


class DenseSearch:
    def __init__(self, root, settings):
        self.collection = open_index(root, settings)
        self.params = settings["embeddings"]
        self.model = load_model(self.params["model"])

    def search(self, query, top_k=5):
        vectors, _ = encode_texts(self.model, [query.strip()], self.params["dimension"],
                                  self.params["batch_size"])
        return retrieve(self.collection, vectors[0], top_k)
